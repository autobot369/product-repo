---
name: mcp-guidelines
description: >
  When any agent in this repo should read local memory, query the Atlassian
  (Jira/Confluence) MCP, or explore real code via a GitHub token. Read this
  before deciding whether to query live systems or use local files.
scope: all-agents
---

# Live-Source Guidelines — When to Query, When to Read Local

## Rule 1 — Sources of truth

Every agent operates from a small set of sources. Never invent code contracts,
Jira ticket states, or Confluence page content from context alone.

| Information type | Source | How |
|---|---|---|
| Curated product knowledge (journeys, funnel flows, prior decisions) | `docs/` in this repo (memory) | Read files directly |
| Live Jira state (ticket status, sprint, ACs, changelog) | Jira — query live | `mcp__atlassian__jira_*` |
| Live Confluence state (specs, decision logs, ADRs) | Confluence — query live | `mcp__atlassian__confluence_*` |
| Real code contracts (class/method names, routes, dependencies) | The codebase on GitHub | GitHub token — `gh` CLI / REST (Rule 2) |

---

## Rule 2 — Grounding stories in real code (GitHub token)

When a story or spec names a class, method, endpoint, or file, ground it in the
**actual code** rather than the PRD/TDD narrative. This repo uses a GitHub token
(`GITHUB_TOKEN` in `.env`) instead of a bespoke code-intelligence service, so any
agent — and any AI tool — can verify contracts directly.

### Always ground before writing Technical Notes in a backend story

1. **Locate the repo/service.** If unknown, list the org's repos:
   `gh repo list <org> --limit 100`, or search across them (below).
2. **Search for the symbol / concept** across code:
   `gh search code "<query>" --owner <org>` (e.g. `"createCart mutation" --owner acme`).
   For a single repo: `gh api "/search/code?q=<query>+repo:<org>/<repo>"`.
3. **Fetch the real signature / file** you intend to cite — never cite a contract
   you have not read:
   `gh api "/repos/<org>/<repo>/contents/<path>?ref=<branch>" --jq '.content' | base64 -d`.
4. **Follow references across files** by repeating the search on the symbols you find,
   for flows that span more than one module.

> Optional upgrade: the official **GitHub MCP server** exposes the same operations as
> `mcp__github__*` tools. If it is configured, prefer it over shelling out to `gh`.
> The grounding *requirement* is the same either way.

### Other triggers

| Situation | Do |
|---|---|
| You don't know which repo owns a feature | `gh search code` across the org, then narrow |
| You need to verify a class/method exists | `gh search code` → fetch the file |
| A TDD names a pattern but you need the real class | `gh search code` with domain terms |
| You need a cross-file dependency chain | search the symbols found in step 2 iteratively |

### When NOT to ground in code

- For pure PM/product/UX artefacts (PRDs, briefs, research) — code adds no value.
- For frontend-only stories with no backend/API contract — skip unless a contract is touched.
- If a prior grounding note already exists for the initiative — read it first; only
  re-query if it is incomplete or stale.

---

## Rule 3 — When to call `mcp__atlassian__jira_*`

### First: resolve the target from the board/space map

Before any Jira action, load **`tools/bmm/config-boards.yaml`** — the single source
of truth for project → board → space mapping. Use it to resolve the Jira project
key and **board ID** (needed to resolve sprints and push stories) and to pick the
right project for an initiative from each project's `summary`. Never guess a board
ID or invent a project key; if the mapping is missing an entry, ask the user.

### Always call before creating or linking stories

- **Duplicate check** — search the target project + epic for existing stories first.
- **Epic resolution** — search the project by initiative keywords before proposing a new epic.
- **Sprint resolution** — `get_sprints_from_board` to resolve the sprint ID; never infer sprint names.

### Other triggers

| Situation | Call |
|---|---|
| Current ticket status, assignee, or AC | `get_issue` |
| Sprint membership of a set of tickets | `get_sprint_issues` |
| Changelog / history on a ticket | `batch_get_changelogs` |
| Search by JQL | `search` |

### When NOT to call Jira

- For product knowledge (features, flows, design decisions) — read `docs/` instead.

---

## Rule 4 — When to call `mcp__atlassian__confluence_*`

### First: resolve the target space/page from the map

Before publishing, load **`tools/bmm/config-boards.yaml`** and resolve the target
Confluence space + `prd_parent_page_id` from `confluence_spaces` (each space's
`summary` says what belongs there). Publish under the mapped parent page.

### Call when you need the live version of a document

- A PRD/spec on Confluence has changed since the local copy — fetch the page.
- ADRs, decision logs, or sprint notes not in `docs/` — search Confluence.
- Before publishing a new page — check the parent exists and get its page ID.

### When NOT to call Confluence

- When the document is already in `docs/` and nothing indicates it is outdated.
- For Jira ticket context — use the Jira MCP, not Confluence search.

---

## Rule 5 — When a source is unavailable or a call fails

Never silently fall back to guessing. Each source has a defined degradation path.

### GitHub token / code access unavailable

1. **Announce it before doing the work** — tell the user code grounding is unavailable
   and that any code-referencing output will be unverified.
2. **Fall back to the TDD/PRD** for Technical Notes, but treat every class/method/
   endpoint/path as a *proposal*, not a confirmed contract.
3. **Flag every affected item** with:
   `⚠️ UNVERIFIED — code access unavailable; contracts not code-checked. Engineering must confirm.`
4. **Record it in the handoff/report** so the gap is visible downstream.

### Atlassian MCP unavailable (`mcp__atlassian__*`)

Follow the pattern in `tools/bmm/tasks/remote-context-discovery.md` (Step 0 blocking
check) and `tools/bmm/tasks/remote-output-push.md`:

- For **context discovery**: show the blocking error and either stop or let the user
  skip — add a note to the report ("Remote context skipped — Atlassian MCP not available").
- For **publishing**: do not fail silently — output the document content for manual
  publishing instead.

### General principle

An unavailable source degrades the *confidence* of the output, never the *honesty* of
it. Always make the degradation visible; never let missing tooling produce output that
looks authoritative but isn't.

---

## Rule 6 — Order of precedence when sources conflict

1. Live Jira state > local `docs/` references (Jira is authoritative for ticket state)
2. Live Confluence page > local `docs/` copy (Confluence is authoritative for specs)
3. Real code (GitHub) > TDD narrative (actual code is authoritative for contracts)
4. TDD > PRD (architecture decisions supersede functional requirements on implementation detail)
5. PRD > phase-summary handoffs (the PRD is the single source of truth for requirements)

---

## Quick reference

```
# Atlassian MCP
mcp__atlassian__jira_search
mcp__atlassian__jira_get_issue
mcp__atlassian__jira_create_issue
mcp__atlassian__jira_batch_create_issues
mcp__atlassian__jira_get_sprints_from_board
mcp__atlassian__jira_add_issues_to_sprint
mcp__atlassian__jira_update_issue
mcp__atlassian__confluence_search
mcp__atlassian__confluence_get_page
mcp__atlassian__confluence_create_page
mcp__atlassian__confluence_update_page

# Code grounding via GitHub token (gh CLI)
gh repo list <org> --limit 100
gh search code "<query>" --owner <org>
gh api "/repos/<org>/<repo>/contents/<path>?ref=<branch>" --jq '.content' | base64 -d
# Optional: GitHub MCP server tools  →  mcp__github__*
```
