# PM-OS Repository

A structured workspace for product teams — documentation, user journeys, PRDs, specs, experiments, and AI-assisted PM tooling. Built on [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) for publishing and the [BMAD Method](https://github.com/bmad-method/BMAD-METHOD) for AI-assisted product workflows.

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
