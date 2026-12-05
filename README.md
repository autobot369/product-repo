<div align="center">

<img src="assets/readme/hero.png" alt="PM-OS: product management with AI agents" width="100%">

<br>

![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude%20Code-ready-8A2BE2)
![Cursor](https://img.shields.io/badge/Cursor-ready-black)
![MkDocs Material](https://img.shields.io/badge/docs-MkDocs%20Material-ff2d78)
![Jira + Confluence](https://img.shields.io/badge/Jira%20%2B%20Confluence-integrated-0052CC)
![License](https://img.shields.io/badge/license-GPL--3.0-blue)

**A workspace where product knowledge is versioned, agents read it first, and a single command takes an idea to dev-ready stories.**

[What you get](#-what-you-get) · [The pipeline](#-the-concept-to-story-pipeline) · [The agents](#-the-agents) · [The docs site](#-the-knowledge-base) · [Quick start](#quick-start--pm-os-wizard) · [Tools](#tools)

</div>

---

## ✨ What you get

| | |
|---|---|
| 🧠 **A knowledge base agents trust** | `docs/` is a MkDocs Material site of PRDs, specs, research and user journeys. It is the agents' *memory*: they read it first, then fetch live Jira and Confluence state only when they need it. |
| 🔁 **A concept-to-story pipeline** | One command runs brief, research, PRD with UX journeys, architecture and Gherkin stories. Four phases, four gates, and a handoff file at each phase boundary. |
| 🤖 **Seven agent personas and eight skills** | Tool-neutral files in `.agent/`. Claude Code and Cursor both load them, and one setup step installs them globally. |
| ✅ **Output contracts** | A phase cannot reach its gate until its document has the required sections. A PRD needs success metrics and embedded UX journeys. Architecture needs at least three recorded decisions. |
| 🧰 **Real tooling around it** | A guided setup wizard, a Confluence-to-Markdown migrator, Jira sprint and release reporting, a memory-drift detector, and a scheduler for Claude-powered workers. |
| 🛡️ **A leak guard** | `tools/leak-scan.sh` runs as a pre-commit hook and blocks organisation-specific content from reaching a public repo. |

## 🔁 The concept-to-story pipeline

<img src="assets/readme/pipeline.png" alt="Four phases from context discovery to backlog, with three review gates between them" width="100%">

Start it from Claude Code:

```
Use @~/.claude/agents/pm.md → [RW] Run PM Execution Workflow
```

- **Optimus Prime** (the PM agent) runs the whole thing and **embodies the other agents in turn**, announcing each switch.
- The first two gates are **party-mode** discussions with a declared agenda and typed outcomes. The third is automatic, with party mode optional, and the last is fully automated. You confirm each outcome before the pipeline moves on.
- A `no-go` stops the run and writes a decision log. An `amend`, `open-items` or `gaps-found` sends the run back to the **specific step that was flagged**, not to the start of the phase.
- Runs resume. If handoff files already exist, the pipeline continues from where it stopped.

**What each phase must produce** before its gate opens:

| Phase | Document | Required sections |
|---|---|---|
| 01 | Product brief | Problem Statement, Target User, Success Metrics, Scope, Out of Scope |
| 01 | Research findings | Executive Summary, Competitive Landscape, Market Lens, Opportunity Assessment, Recommendations (at least 3) |
| 02 | PRD | Problem & Opportunity, Objective, Success Metrics (at least 2), Functional Requirements, Non-Functional Requirements, User Journeys, Out of Scope |
| 03 | Architecture decisions | Context Summary, Data Model, API Contracts, Key Decisions (at least 3), Open Technical Risks |
| 04 | Story intent | Per feature: user story, acceptance criteria, PRD section reference |

## 🤖 The agents

<img src="assets/readme/agents.png" alt="The seven agents: Optimus Prime, Bumblebee, Arcee, Wheeljack, Ironhide, Ratchet and Red Alert" width="100%">

Each agent is a plain Markdown file with an activation sequence and a menu, so you can read one in a minute and change it in five. When you invoke an agent it loads `tools/bmm/config.yaml`, greets you by name, and shows its menu. This is the menu defined for Optimus Prime in [`.agent/agents/pm.md`](.agent/agents/pm.md):

```text
[MH] Redisplay Menu Help
[CH] Chat with the Agent about anything
[RW] Run PM Execution Workflow     full concept-to-story pipeline
[CP] Create PRD                    with Confluence context and output-contract validation
[PB] Create Product Brief          problem, target user, success metrics, scope
[VP] Validate PRD                  12 steps: density, traceability, measurability, domain compliance, completeness
[EP] Edit PRD                      update an existing PRD
[IR] Implementation Readiness      PRD <-> architecture traceability and epic coverage
[CC] Course Correction             decide how to proceed if a major change appears mid-implementation
[PM] Start Party Mode              multi-agent discussion for gates, alignment and brainstorming
[DA] Dismiss Agent
```

Or skip the menu and use a slash command: `/create-product-brief`, `/market-research`, `/create-prd`, `/ux-journeys`, `/create-architecture`, `/confluence-user-stories`, `/user-stories` and `/memory-sync`. Need a quick change instead of the full pipeline? Ask the PM agent for a **quick spec**.

## 📚 The knowledge base

`mkdocs serve` turns `docs/` into a searchable site with light and dark themes, sections for PRDs, specs, research, experiments, user journeys and the product log, and Mermaid diagrams with a zoom lightbox.

<table>
<tr>
<td width="50%"><img src="assets/readme/docs-site-light.png" alt="The docs site home page in light mode"><br><sub><b>Light.</b> The knowledge-base home page.</sub></td>
<td width="50%"><img src="assets/readme/docs-site-dark.png" alt="The docs site home page in dark mode"><br><sub><b>Dark.</b> It follows your OS preference.</sub></td>
</tr>
</table>

**User journeys are the primary memory.** Each journey carries a small block of frontmatter that links it to live work, so an agent can read the curated story first and then ask Jira or Confluence what has changed:

```yaml
live_refs:
  jira_epics: [PROJ-123]
  jira_labels: [checkout]
  confluence_pages: [123456789]
```

The `memory-sync` tool compares those links with Jira and Confluence on a schedule and flags journeys that have drifted.

---

## Repository Structure

```
├── docs/                  # Knowledge base — the agents' persistent MEMORY (MkDocs)
│   ├── user-journeys/     # Curated flows by funnel stage (primary memory; live_refs frontmatter)
│   ├── PRDs/              # Product requirement documents
│   ├── specs/             # Technical and functional specifications
│   ├── research/          # UX research, competitive analysis, discovery
│   ├── experiments/       # A/B tests and experiment definitions
│   └── product-log/       # Historical product decisions
│
├── tools/                 # Internal utilities
│   ├── config.yml         # Shared non-secret configuration for all tools
│   ├── setup/             # PM OS Wizard — interactive workspace setup CLI
│   ├── bmm/               # PM workflow engine (concept → PRD → epics → stories)
│   │   ├── config.yaml       #   engine settings (per-repo)
│   │   └── config-boards.yaml #   project → board → space mapping (single source of truth)
│   ├── memory-sync/       # Keeps docs/ journey memory in step with Jira/Confluence
│   ├── confluence-migration/  # Migrates Confluence spaces into docs/ as Markdown
│   ├── jira-monitor/      # Sprint, release, demand, and pipeline reporting
│   ├── pm-workers/        # Claude-powered agents for PRD creation and research
│   ├── agent-persona-skill-builder/  # CLI to generate new agent/persona/skill files
│   └── leak-scan.sh       # Guards against committing org-specific content
│
├── .agent/               # Tool-neutral AI config — agent.md, mcp-guidelines, agents, skills, personas
├── .cursor/              # Cursor rules (.cursorrules) mirroring .agent/agent.md
├── .github/workflows/    # CI: leak-scan; memory-sync (opt-in, disabled by default)
├── CLAUDE.md              # One-line include → .agent/agent.md (Claude Code entry)
├── tests/                 # Tests for tooling and automation
├── setup.sh               # One-command workspace bootstrapper
├── requirements.txt       # Consolidated Python dependencies (incl. MkDocs Material)
├── .env.example           # Credential template — copy to .env
└── mkdocs.yml             # Documentation site configuration
```

> **`docs/` is memory, not a mirror.** Agents read `docs/` first for curated,
> durable product context, then fetch live Jira/Confluence state via the Atlassian
> MCP on demand. `tools/memory-sync/` keeps that memory current on a schedule.

---

## Prerequisites

| Requirement | Notes |
|-------------|-------|
| Python 3.10+ | Each tool manages its own virtualenv |
| [Claude Code](https://claude.ai/code) or Cursor | Reads `.agent/` — agent config is tool-neutral |
| Atlassian account | Confluence + Jira access with an [API token](https://id.atlassian.com/manage-profile/security/api-tokens) |
| Anthropic API key | For Claude-powered agents and classifier fallback |
| GitHub token *(optional)* | Read-only PAT so agents can ground Technical Notes in real code |

---

## Quick Start — PM OS Wizard

Clone the repo and run one command. The wizard handles everything: virtual environment, dependencies, configuration, and optional Confluence import.

```bash
git clone <your-fork-url>
cd product-repo
./setup.sh
```

The wizard walks you through these guided steps (optional ones can be skipped):

| Step | What happens |
|------|-------------|
| 1 — Team Identity | Sets your squad name, PM name, and MkDocs site title |
| 2 — Atlassian Credentials | Securely writes your email + API token to `.env` (never to tracked files) and validates live |
| 3 — GitHub Token *(optional)* | Stores a read-only `GITHUB_TOKEN` in `.env` so agents can ground Technical Notes in real code |
| 4 — Jira | Registers your project keys, plus a **board ID + one-line summary** per project → `config-boards.yaml` |
| 5 — Confluence | Maps your space key, a per-space summary, and optional parent page IDs for PRDs, research, and reports |
| 6 — Claude / BMM | Selects your primary Claude model, language, and skill level |
| 7 — Agent Templates | Opens each `.agent/agents/` persona and `.agent/skills/` file for you to personalise |
| 8 — Global Claude Install | Copies agents, skills, and the BMM engine into `~/.claude/` so they load in every repo |
| 9 — Live Memory *(optional)* | Enables the scheduled `memory-sync` GitHub Action that keeps `docs/` journeys in step with Jira/Confluence |
| 10 — Migration *(optional)* | Imports your existing Confluence space into `docs/` as versioned Markdown |

> The wizard writes credentials to `.env`, non-secret settings to `tools/config.yml`,
> the project/board/space mapping to `tools/bmm/config-boards.yaml`, and engine
> settings to `tools/bmm/config.yaml`. Re-run any step later with
> `python -m tools.setup reconfigure`.

After setup:

```bash
mkdocs serve                        # preview your knowledge base at http://localhost:8000
python -m tools.setup check         # verify all integrations are reachable
python -m tools.setup reconfigure   # update any section later via menu
```

### Manual configuration (advanced)

If you prefer to configure by hand:

- **Credentials** → `.env` (copy from `.env.example`; never committed).
- **Shared tool settings** → `tools/config.yml`.
- **Project → board → space mapping** → `tools/bmm/config-boards.yaml` — the single
  source of truth agents load before any Jira/Confluence action (board IDs, target
  spaces/pages, and a summary of each so agents pick the right target).
- **BMM engine settings** → `tools/bmm/config.yaml`.

See each tool's README for the full reference: [pm-workers](tools/pm-workers/README.md) · [jira-monitor](tools/jira-monitor/README.md) · [confluence-migration](tools/confluence-migration/README.md) · [memory-sync](tools/memory-sync/README.md)

### AI agents and skills

The AI config is **tool-neutral**: it lives in `.agent/` (agent personas in `.agent/agents/`, slash-command skills in `.agent/skills/`, MCP/code-grounding rules in `.agent/mcp-guidelines.md`) with the BMM workflow engine in `tools/bmm/`. Claude Code loads it via the root `CLAUDE.md` (a one-line `@.agent/agent.md` include); Cursor loads it via `.cursor/.cursorrules`. There are 7 role agents — Optimus Prime (pm), Bumblebee (analyst), Wheeljack (architect), Arcee (ux-designer), Ironhide (sm), Ratchet (dev), Red Alert (qa).

The Global Claude Install step of the setup wizard copies agents, skills, and the BMM engine into `~/.claude/` so they load automatically in every repo you work from — not just this one. To reinstall or update the global tools after pulling changes, run:

```bash
python -m tools.setup reconfigure   # → "Install global Claude tools"
```

---

## Tools

| Tool | What it does | Details |
|------|-------------|---------|
| **PM OS Wizard** | One-command interactive setup CLI — configures the full workspace for any team | [tools/setup/](tools/setup/) |
| **BMM** | AI-assisted PM workflows: brief → PRD → epics → stories | [tools/bmm/README.md](tools/bmm/README.md) |
| **Memory Sync** | Keeps `docs/` journey memory in step with Jira/Confluence (drift detector + agent refresh) | [tools/memory-sync/README.md](tools/memory-sync/README.md) |
| **Confluence Migration** | Converts Confluence spaces into versioned Markdown in `docs/` | [tools/confluence-migration/](tools/confluence-migration/) |
| **Jira Monitor** | Sprint, release, and demand reporting published to Confluence | [tools/jira-monitor/README.md](tools/jira-monitor/README.md) |
| **PM Workers** | Claude-powered slash commands for PRD creation, research, and story generation | [tools/pm-workers/](tools/pm-workers/) |
| **Agent/Persona/Skill Builder** | CLI to scaffold new token-optimized agent, persona, and skill files | [tools/agent-persona-skill-builder/](tools/agent-persona-skill-builder/) |

---

## Contributing

### Adding product docs

1. **A user journey** (the primary memory) — copy [`docs/user-journeys/_journey-template.md`](docs/user-journeys/_journey-template.md) into the relevant funnel folder and keep its `live_refs` frontmatter filled so agents can fetch live Jira/Confluence state on demand:
   ```yaml
   ---
   title: "Checkout — user journey"
   status: draft            # draft | in-review | approved | deprecated
   owner: "your-name"
   updated: 2026-01-01
   tags: [bottom-funnel, checkout]
   live_refs:
     jira_epics: [PROJ-123]
     jira_labels: [checkout]
     confluence_pages: [123456789]
   ---
   ```
2. **Any other doc** — create a file in the appropriate `docs/` subdirectory with a `title` and `status` in its frontmatter, and it appears in the MkDocs nav automatically.
3. **From Confluence** — run the confluence-migration pipeline. Synced files are updated on subsequent runs; do not hand-edit them.
4. **From BMM output** — review files in `tools/bmm/output/` (gitignored), then copy approved artefacts into the relevant `docs/` subdirectory.

### Adding docs sections

When adding a new top-level directory under `docs/`, update the `nav` in `mkdocs.yml` and add an `index.md` to the new directory.

---

## Environment Variables

| Variable | Where used |
|----------|-----------|
| `ATLASSIAN_EMAIL` | confluence-migration, jira-monitor, pm-workers, memory-sync |
| `ATLASSIAN_API_TOKEN` | confluence-migration, jira-monitor, pm-workers, memory-sync |
| `ANTHROPIC_API_KEY` | pm-workers agents, confluence-migration classifier fallback |
| `GITHUB_TOKEN` *(optional)* | Code grounding — agents verify real contracts before writing Technical Notes |

All are stored in `.env` (gitignored). For the scheduled **memory-sync** GitHub Action, add `ATLASSIAN_EMAIL` and `ATLASSIAN_API_TOKEN` as repo secrets (Settings → Secrets → Actions).


---

## License

[GNU General Public License v3.0](LICENSE)
