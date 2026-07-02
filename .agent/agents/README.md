# Agent Architecture
> **Status:** Active | **Last Updated:** 2026-04-02

This document describes the agent roster, orchestration model, gate protocol, and operational constraints for the BMM v2.0 workflow system.

---

## Core Agent Registry

| Agent ID | File | Persona | Role in Pipeline | Primary Model |
| :--- | :--- | :--- | :--- | :--- |
| `AG-PM` | `pm.md` | Optimus Prime | **Pipeline Orchestrator** — owns all phases, embodies other agents in sequence, runs gates | claude-sonnet-4-6 |
| `AG-ANALYST` | `analyst.md` | Bumblebee | Phase 01 — market research, competitive analysis, product briefs | claude-sonnet-4-6 |
| `AG-UX` | `ux-designer.md` | Arcee | Phase 02 — user journey mapping, inline UX into PRD | claude-sonnet-4-6 |
| `AG-ARCH` | `architect.md` | Wheeljack | Phase 03 — data model, API contracts, ADRs, gate challenger | claude-sonnet-4-6 |
| `AG-SM` | `sm.md` | Ironhide | Phase 04 — Gherkin story authoring, Jira push, Gherkin validation | claude-sonnet-4-6 |
| `AG-DEV` | `dev.md` | Ratchet | Phase 04 — code-grounded Technical Notes and TDD (via GitHub token) | claude-sonnet-4-6 |
| `AG-QA` | `qa.md` | Red Alert | Phase 04 — test plans, acceptance-criteria review, risk assessment | claude-sonnet-4-6 |

---

## Orchestration Model

Optimus Prime (AG-PM) is the **pipeline orchestrator**. When the user selects `[RW] Run PM Execution Workflow`, Optimus Prime:

1. Loads `tools/bmm/workflows/pm-execution.yaml` and reads all phases, gates, and skill bindings
2. Executes each phase by **embodying the relevant agent** — loading their `.md` file and adopting their persona fully for the duration of that step
3. Announces every agent switch: `"— Switching to [Name] ([role]) for [step] —"`
4. Writes a handoff file (`tools/bmm/output/handoff-{N}.md`) at the end of every phase
5. Checks the output contract for each phase before launching a gate
6. Facilitates party-mode gates with the declared participants
7. Resumes mid-pipeline if handoff files already exist (no restart from Phase 01)

**Entry point:**
```
Use @.agent/agents/pm.md → [RW] Run PM Execution Workflow
```

---

## Pipeline: Agent × Phase × Skill

```
Phase 01 — Context Discovery
  AG-ANALYST (Bumblebee)   → /market-research        → research/research-findings.md
  AG-PM (Optimus Prime)        → /create-product-brief   → briefs/product-brief.md
  ──────────────────────────────────────────────────────────────
  Gate: Strategic Alignment  [party-mode: Optimus Prime + Bumblebee + Wheeljack]
  Outcome: go | amend-brief | no-go

Phase 02 — Solutioning Sprint
  AG-PM (Optimus Prime)        → /create-prd             → prds/final-prd.md
  AG-UX (Arcee)       → /ux-journeys            → inline into final-prd.md
  PRD validator runs automatically before gate
  ──────────────────────────────────────────────────────────────
  Gate: Technical Readiness  [party-mode: Optimus Prime + Arcee + Wheeljack]
  Outcome: go | open-items | no-go

Phase 03 — Architecture
  AG-ARCH (Wheeljack)   → /create-architecture    → architecture-decisions.md
  Readiness check runs automatically
  ──────────────────────────────────────────────────────────────
  Gate: Implementation Readiness  [auto-pass or party-mode: Optimus Prime + Wheeljack]
  Outcome: ready | gaps-found (targeted Phase 02 return)

Phase 04 — One-Shot Backlog
  AG-PM (Optimus Prime)        → /confluence-user-stories → stories/story-intent.md
  AG-SM (Ironhide)         → /user-stories            → stories/*.md + Jira
  Gherkin validator runs automatically
  ──────────────────────────────────────────────────────────────
  Gate: Backlog Complete  [automated]
  Outcome: complete | validator-failures (Ironhide re-runs failing stories only)
```

---

## Handover Chain

Phase boundary context is carried via handoff files — not verbal context or assumptions.

| Phase end | Handoff file | Written by | Read by |
| :--- | :--- | :--- | :--- |
| Phase 01 | `tools/bmm/output/handoff-01.md` | Optimus Prime (PM) | Optimus Prime (PM) at Phase 02 start |
| Phase 02 | `tools/bmm/output/handoff-02.md` | Optimus Prime (PM) | Wheeljack (Arch) at Phase 03 start |
| Phase 03 | `tools/bmm/output/handoff-03.md` | Wheeljack (Arch) | Optimus Prime (PM) at Phase 04 start |

Each handoff records: outputs produced, gate outcome + rationale, key decisions, assumptions to carry forward, items not to re-open, and orchestrator signals (boolean flags checked by the pipeline).

Template: `tools/bmm/data/handoff-template.md`

---

## Gate Protocol

All phase gates use **Party Mode** (`tools/bmm/core/workflows/party-mode/workflow.md`) as the mechanism — a structured multi-agent discussion with a declared agenda and typed outcomes.

| Gate | Mechanism | Participants | Outcome options |
| :--- | :--- | :--- | :--- |
| Strategic Alignment (01→02) | Party Mode | Optimus Prime + Bumblebee + Wheeljack | go / amend-brief / no-go |
| Technical Readiness (02→03) | Party Mode | Optimus Prime + Arcee + Wheeljack | go / open-items / no-go |
| Implementation Readiness (03→04) | Auto + optional Party Mode | Optimus Prime + Wheeljack | ready / gaps-found |
| Backlog Complete (04→publish) | Automated | — | complete / validator-failures |

Gate rules:
- Output contract must be satisfied before a gate launches
- User must confirm gate outcome before the pipeline advances
- `no-go` terminates the workflow and writes a decision log
- `amend` / `open-items` / `gaps-found` return to the **specific flagged step only**, not the phase start

---

## Multi-Agent Collaboration (Party Mode)

Party Mode (`[PM]` menu item on any agent) spawns a structured multi-agent discussion. The orchestrator loads each participant's agent file and embodies them in turn, maintaining strict persona consistency.

**Gate use:** Optimus Prime launches party mode at each phase gate with the declared participants and agenda.

**Ad-hoc use:** Any agent can invoke `[PM]` for open-ended brainstorming or cross-agent critique outside the pipeline.

---

## Knowledge / RAG Sources

All agents read from two sources before generating output:

1. **`docs/`** — local MkDocs knowledge base (PRDs, research, user journeys, specs) — configured as `project_knowledge` in `tools/bmm/config.yaml`
2. **Confluence** — live space search via Atlassian MCP — run by `tools/bmm/tasks/remote-context-discovery.md` at the start of each phase

Generated artifacts land in `tools/bmm/output/` (gitignored) and are committed to `docs/` selectively once reviewed.

---

## Constraints

### Model
- All agents default to **`claude-sonnet-4-6`** (configured in `tools/bmm/config.yaml` → `primary_model`).
- Model is not pinned per-agent — the ambient Claude session model is used unless overridden in config.

### Privacy
- No PII in any document committed to `docs/` — these files are git-tracked and published via MkDocs.
- Research and story outputs in `tools/bmm/output/` are gitignored by default.
- Agents do not transmit data to external endpoints independently — all external calls go through the user's Claude session.

### Operational
- Agents are **synchronous and interactive** — human-in-the-loop at every gate and approval step.
- Each agent must load `tools/bmm/config.yaml` before any output — failure to load config is a hard stop.
- Agents do not execute menu items automatically; all actions require explicit user selection.
- Skills take precedence over BMM workflow files when both are present — skills are the canonical layer.

---

## Usage

```
# Full pipeline (recommended)
Use @.agent/agents/pm.md → [RW] Run PM Execution Workflow

# Standalone agent
Use @.agent/agents/pm.md — create a PRD for [feature]
Use @.agent/agents/analyst.md — run market research on [topic]
Use @.agent/agents/architect.md — review architecture for [system]

# Standalone skill
/create-product-brief   Initiative: Mobile Checkout  Idea: reduce drop-off at payment
/market-research        Topic: AI personalisation in retail 2026
/create-prd             Initiative: One-tap Checkout  ...
```

## See also

- [.agent/skills/README.md](../skills/README.md) — full skill registry and capability matrix
- [tools/bmm/workflows/pm-execution.yaml](../../tools/bmm/workflows/pm-execution.yaml) — full pipeline definition with gates and output contracts
- [tools/bmm/data/handoff-template.md](../../tools/bmm/data/handoff-template.md) — phase handoff contract template
- [tools/bmm/config.yaml](../../tools/bmm/config.yaml) — model, language, and path configuration
