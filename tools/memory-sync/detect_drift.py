"""
detect_drift.py — flag journey "memory" docs whose live sources have changed.

This is the no-LLM half of memory-sync: it reads the `live_refs` frontmatter on
every journey doc under docs/user-journeys/, checks whether the referenced Jira
epics / Confluence pages have been updated since the last sync (via the Atlassian
REST API), and writes SYNC_REPORT.md listing the journeys that need a refresh.

Rewriting the doc body from those changes is the agent's job — run the
`/memory-sync` skill (which uses the Atlassian MCP live). This script just detects
drift so a human or the scheduled workflow knows what to refresh.

Usage:
    python tools/memory-sync/detect_drift.py            # incremental (since last_sync)
    python tools/memory-sync/detect_drift.py --full     # ignore last_sync, check all
    python tools/memory-sync/detect_drift.py --save      # persist last_sync on success

Credentials come from .env (ATLASSIAN_EMAIL, ATLASSIAN_API_TOKEN); the base URL
from tools/config.yml (atlassian.base_url). If credentials are missing the script
degrades honestly: it reports what it *would* check and exits 0.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
JOURNEYS_DIR = REPO_ROOT / "docs" / "user-journeys"
REPORT_FILE = Path(__file__).parent / "SYNC_REPORT.md"

sys.path.insert(0, str(Path(__file__).parent))
import state  # noqa: E402  (local module)


def _load_env() -> None:
    try:
        from dotenv import load_dotenv
        load_dotenv(REPO_ROOT / ".env")
    except ImportError:
        pass


def _base_url() -> str | None:
    cfg = REPO_ROOT / "tools" / "config.yml"
    if not cfg.exists():
        return None
    data = yaml.safe_load(cfg.read_text()) or {}
    return (data.get("atlassian") or {}).get("base_url")


_FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


def _read_frontmatter(path: Path) -> dict:
    m = _FRONTMATTER.match(path.read_text())
    if not m:
        return {}
    try:
        return yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return {}


def _journey_files() -> list[Path]:
    return [
        p for p in JOURNEYS_DIR.rglob("*.md")
        if p.name != "index.md" and not p.name.startswith("_")
    ]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true", help="check all refs, ignore last_sync")
    ap.add_argument("--save", action="store_true", help="persist last_sync on success")
    args = ap.parse_args()

    _load_env()
    since = None if args.full else state.load_last_sync()
    since_display = "all history (full)" if args.full else state.last_sync_display()
    print(f"[memory-sync] detecting drift since: {since_display}")

    journeys = _journey_files()
    if not journeys:
        print("[memory-sync] no journey docs found under docs/user-journeys/ — nothing to check.")
        REPORT_FILE.write_text("# Memory Sync Report\n\nNo journey docs to check.\n")
        return 0

    email = os.getenv("ATLASSIAN_EMAIL")
    token = os.getenv("ATLASSIAN_API_TOKEN")
    base_url = _base_url()

    refs_by_journey: dict[str, dict] = {}
    for p in journeys:
        fm = _read_frontmatter(p)
        live = fm.get("live_refs") or {}
        if live.get("jira_epics") or live.get("confluence_pages"):
            refs_by_journey[str(p.relative_to(REPO_ROOT))] = live

    if not (email and token and base_url):
        # Honest degradation — no credentials, so report scope without querying.
        lines = ["# Memory Sync Report", "",
                 "⚠️ Atlassian credentials not configured — drift not checked.",
                 "Set ATLASSIAN_EMAIL / ATLASSIAN_API_TOKEN in .env and atlassian.base_url",
                 "in tools/config.yml, then re-run.", "",
                 f"Journeys with live_refs that *would* be checked: {len(refs_by_journey)}"]
        for j in sorted(refs_by_journey):
            lines.append(f"- {j}")
        REPORT_FILE.write_text("\n".join(lines) + "\n")
        print("[memory-sync] credentials missing — wrote scope-only report, exiting 0.")
        return 0

    from requests.auth import HTTPBasicAuth
    import requests

    sess = requests.Session()
    sess.auth = HTTPBasicAuth(email, token)
    sess.headers.update({"Accept": "application/json"})
    base_url = base_url.rstrip("/")

    def _updated_after(dt_str: str) -> bool:
        if since is None:
            return True
        try:
            return datetime.fromisoformat(dt_str.replace("Z", "+00:00")) > since
        except ValueError:
            return True

    stale: dict[str, list[str]] = {}
    for journey, live in sorted(refs_by_journey.items()):
        changed: list[str] = []
        for epic in live.get("jira_epics") or []:
            try:
                r = sess.get(f"{base_url}/rest/api/3/issue/{epic}",
                             params={"fields": "updated,summary"}, timeout=30)
                if r.status_code == 200:
                    f = r.json().get("fields", {})
                    if _updated_after(f.get("updated", "")):
                        changed.append(f"Jira {epic} updated ({f.get('summary', '')[:60]})")
                elif r.status_code == 404:
                    changed.append(f"Jira {epic} not found (404) — check the ref")
            except requests.RequestException as e:
                changed.append(f"Jira {epic} check failed: {e}")
        for page in live.get("confluence_pages") or []:
            try:
                r = sess.get(f"{base_url}/wiki/api/v2/pages/{page}",
                             params={"body-format": "storage"}, timeout=30)
                if r.status_code == 200:
                    ver = (r.json().get("version") or {}).get("createdAt", "")
                    if _updated_after(ver):
                        changed.append(f"Confluence page {page} updated")
                elif r.status_code == 404:
                    changed.append(f"Confluence page {page} not found (404) — check the ref")
            except requests.RequestException as e:
                changed.append(f"Confluence page {page} check failed: {e}")
        if changed:
            stale[journey] = changed

    # Write report
    lines = ["# Memory Sync Report", "",
             f"Checked {len(refs_by_journey)} journey docs since {since_display}.", ""]
    if not stale:
        lines.append("✅ No drift detected — memory is current.")
    else:
        lines.append(f"🔄 {len(stale)} journey doc(s) need a refresh:")
        lines.append("")
        for journey, changes in stale.items():
            lines.append(f"### `{journey}`")
            for c in changes:
                lines.append(f"- {c}")
            lines.append("")
        lines.append("Run the `/memory-sync` skill to refresh these docs from live sources "
                     "(it uses the Atlassian MCP), then commit the updates.")
    REPORT_FILE.write_text("\n".join(lines) + "\n")
    print(f"[memory-sync] {len(stale)} stale / {len(refs_by_journey)} checked — report: {REPORT_FILE}")

    if args.save:
        state.save_last_sync(datetime.now(timezone.utc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
