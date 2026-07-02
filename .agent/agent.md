# agent.md — PM-OS System Prompt (repo-scoped)

This file is the tool-neutral system prompt for this repository. It is loaded by:

- **Claude Code** — via the root `CLAUDE.md`, which is a one-line `@.agent/agent.md` include.
- **Cursor** — via `.cursor/.cursorrules`, which mirrors this file.
- **Any other agent** — point your tool's rules/system-prompt at this file.

Keeping the source of truth in `.agent/` (not a tool-specific folder) is what makes
the workspace agent-agnostic. See [`.agent/mcp-guidelines.md`](mcp-guidelines.md) for
the rules on when to query live systems (Atlassian, GitHub) versus read local files.

---

## Project Overview

PM-OS is a product-management workspace: a curated knowledge base (`docs/`) plus a
BMAD-Method workflow engine (`tools/bmm/`) that takes an initiative from concept →
product brief → PRD → architecture → backlog. The docs site is built with
[MkDocs Material](https://squidfunk.github.io/mkdocs-material/).

---

## Repository Structure

```
.agent/                  # Tool-neutral AI config (source of truth)
├── agent.md             # This file — repo system prompt
├── mcp-guidelines.md    # When to call Atlassian / GitHub / read local files
├── agents/              # Role personas (pm, analyst, architect, ux-designer, sm, dev, qa)
├── personas/            # User archetypes for design/research
├── skills/              # Task-scoped playbooks (create-prd, user-stories, …)
└── global-CLAUDE.md     # Template installed to ~/.claude/CLAUDE.md by the setup wizard

docs/                    # Knowledge base — the agent's persistent MEMORY (MkDocs source)
tools/                   # Engines and utilities
├── bmm/                 # BMM workflow engine (config.yaml + core/ + workflows/)
├── memory-sync/         # Keeps docs/ memory current from Jira/Confluence via Atlassian MCP
├── confluence-migration/# One-time Confluence → Markdown import
├── jira-monitor/        # Sprint/release/demand reporting → Confluence
└── pm-workers/          # Scriptable PM agents backing the automations
tests/
mkdocs.yml
```

---

## Knowledge Contract — two sources of truth

Agents operate from exactly two sources. Read
[`.agent/mcp-guidelines.md`](mcp-guidelines.md) before any live query.

| Need | Source | How |
|---|---|---|
| Curated product knowledge (journeys, funnel flows, prior decisions) | `docs/` — the repo's memory | Read files directly |
| Live Jira state (ticket status, sprint, ACs, changelog) | Jira — query live | `mcp__atlassian__jira_*` |
| Live Confluence state (specs, decision logs, ADRs) | Confluence — query live | `mcp__atlassian__confluence_*` |
| Real code contracts (class/method names, routes, dependencies) | The codebase on GitHub | GitHub token (`gh` / REST) — see mcp-guidelines Rule 2 |

Never invent code contracts, ticket states, or page content from context alone. If
you need live data, query it — and if the source is unavailable, degrade honestly
(flag output as unverified) rather than guessing.

**`docs/` is memory, not a mirror.** It holds curated, durable product knowledge.
Live ticket/spec state lives in Atlassian and is fetched on demand; the
`tools/memory-sync/` job refreshes the memory on a schedule.

---

## AI Agent Roles

Role personas live in `.agent/agents/`. This workspace uses an Autobots naming theme.

| Agent | Persona | Best for |
|---|---|---|
| `pm.md` | Optimus Prime | Pipeline orchestrator — PRDs, requirements, stakeholder alignment |
| `analyst.md` | Bumblebee | Market research, competitive analysis, product briefs |
| `architect.md` | Wheeljack | Data model, API contracts, ADRs |
| `ux-designer.md` | Arcee | User-journey mapping, inline UX for PRDs |
| `sm.md` | Ironhide | Gherkin stories, sprint planning, retrospectives |
| `dev.md` | Ratchet | Story-level implementation notes, TDD |
| `qa.md` | Red Alert | Test plans, acceptance-criteria review, risk |

**Invoke an agent (in-repo):**
```
Use @.agent/agents/pm.md — create a PRD for [feature]
Use @.agent/agents/analyst.md — run market research on [topic]
```

**Skills** (task playbooks) live in `.agent/skills/` — invoke via `/create-prd`,
`/user-stories`, `/ux-journeys`, `/market-research`, etc.

> The setup wizard's global-install step (Step 7) copies agents, skills, and the BMM
> engine into `~/.claude/` so Claude Code discovers them as native subagents/skills in
> every repo. In-repo, agents also work via the `@.agent/…` references above.

---

## BMM Workflow Engine

`tools/bmm/` is a PM-scoped BMAD-Method engine.

- **Config:** `tools/bmm/config.yaml` — `project_knowledge` (memory dir) and
  `output_folder` (generated artifacts, gitignored).
- **Board & space mapping:** `tools/bmm/config-boards.yaml` — the single source of
  truth for Jira project → board ID → Confluence space, with a summary of each.
  Agents load it before any Jira/Confluence action (see mcp-guidelines Rules 3–4).
  The setup wizard generates it from your project/board/space inputs.
- **Run the full flow:** invoke `pm.md` → *Run PM Execution Workflow*
  (`tools/bmm/workflows/pm-execution.yaml`).
- **Outputs** land in `tools/bmm/output/` (gitignored); publish to Confluence via MCP
  or promote into `docs/` once reviewed.

---

## MkDocs Commands

```bash
source .venv/bin/activate
mkdocs serve      # local dev with live reload
mkdocs build      # build static site
mkdocs gh-deploy  # deploy to GitHub Pages
```
