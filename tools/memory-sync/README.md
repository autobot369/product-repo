# tools/memory-sync

Keeps the repo's journey **memory** (`docs/user-journeys/`) in step with live
Jira/Confluence state. `docs/` is curated, durable memory — not a live mirror — so
this tool detects when the underlying sources have moved and helps refresh the docs.

## The model

Each journey doc carries `live_refs` frontmatter pointing at the Jira epics and
Confluence pages it describes. Memory-sync works in two halves:

| Half | What it does | How it runs |
|---|---|---|
| **Detect drift** (`detect_drift.py`) | Reads every journey's `live_refs`, checks whether the referenced epics/pages changed since the last sync, writes `SYNC_REPORT.md`. No LLM. | Locally or in CI (Atlassian REST) |
| **Refresh** (`/memory-sync` skill) | Rewrites the flagged journey docs from live state via the Atlassian MCP, preserving curated prose. | In your agent (Claude Code / Cursor) |

The split is deliberate: drift detection is cheap and deterministic (good for a
schedule); rewriting memory needs judgement (an agent, live MCP).

## Files

| File | What it is |
|---|---|
| `detect_drift.py` | Drift detector — flags stale journeys via Atlassian REST |
| `state.py` | Last-sync timestamp helper |
| `.sync_state.json` | Runtime — last successful sync timestamp (gitignored) |
| `SYNC_REPORT.md` | Runtime — the latest drift report (gitignored) |

## Usage

```bash
# Detect drift since the last sync (writes SYNC_REPORT.md)
python tools/memory-sync/detect_drift.py

# Force a full check and persist the sync timestamp
python tools/memory-sync/detect_drift.py --full --save
```

Credentials: `ATLASSIAN_EMAIL` / `ATLASSIAN_API_TOKEN` from `.env`, base URL from
`tools/config.yml` (`atlassian.base_url`). With no credentials the detector writes a
scope-only report and exits cleanly.

Then, in your agent, refresh the flagged docs:

```
/memory-sync            # syncs everything in SYNC_REPORT.md
/memory-sync  Journey: docs/user-journeys/Bottom_Funnel/checkout.md
```

## Live memory (scheduled)

To keep memory current automatically, enable the **memory-sync GitHub Action**
(`.github/workflows/memory-sync.yml`). It runs `detect_drift.py` on a schedule and
opens a PR with `SYNC_REPORT.md` as the body when journeys have drifted. The setup
wizard offers to turn this on and lists the repo secrets it needs. It is
disabled-by-default (manual dispatch) until you enable the schedule.
