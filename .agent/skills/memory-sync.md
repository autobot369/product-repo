---
name: memory-sync
description: >
  Refresh the repo's journey "memory" (docs/user-journeys/) from live Jira/Confluence
  state via the Atlassian MCP. Use when journeys have drifted from reality — e.g. after
  detect_drift.py flags them, or on a schedule. Invoke with `/memory-sync`.
---

# /memory-sync — refresh journey memory from live sources

`docs/user-journeys/` is the workspace's durable **memory**. It is not a live mirror:
it holds curated current-state descriptions, each tied to live sources via `live_refs`
frontmatter. This skill brings a journey back in step with reality using the
**Atlassian MCP** (see [`.agent/mcp-guidelines.md`](../mcp-guidelines.md) Rules 3–4).

## Inputs

- `Journey:` (optional) — path to a specific journey doc. If omitted, sync every
  journey flagged in `tools/memory-sync/SYNC_REPORT.md`; if that's absent, sync all
  journeys with `live_refs`.

## Procedure

1. **Scope.** Resolve the target journey file(s). For each, read its `live_refs`
   frontmatter: `jira_epics`, `jira_labels`, `confluence_pages`.

2. **Fetch live state (Atlassian MCP).** Per mcp-guidelines:
   - For each epic in `jira_epics`: `mcp__atlassian__jira_get_issue` (status, summary,
     ACs, recent changelog). For `jira_labels`: `mcp__atlassian__jira_search` by label.
   - For each page in `confluence_pages`: `mcp__atlassian__confluence_get_page`.
   - If the MCP is unavailable, STOP and degrade per Rule 5 — do not invent state.

3. **Reconcile.** Compare live state against the journey body. Update only what has
   changed: flow steps, statuses, and any facts the live sources now contradict.
   Preserve the author's structure, voice, and any `⚠️ UNVERIFIED` flags still unresolved.

4. **Update frontmatter.** Bump `updated:` to today; if new epics/pages surfaced (e.g.
   via a label sweep), add them to `live_refs`. Never remove a ref without noting why.

5. **Summarise.** List, per journey, what changed and why (cite the ticket/page).
   Write nothing you did not fetch from a live source.

## Output

- Edited journey file(s) under `docs/user-journeys/`.
- A short change summary for the user (and, in a scheduled run, the PR body).

## Guardrails

- Curated memory only — do not paste raw ticket dumps; distill into current-state prose.
- Honesty over completeness: if a source can't be fetched, flag the gap, don't guess.
- Keep edits reviewable — one journey per logical change; commit with a clear message.
