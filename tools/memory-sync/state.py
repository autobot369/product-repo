"""
state.py — load/save memory-sync state between runs.

State file: tools/memory-sync/.sync_state.json  (gitignored)
Stores a single ISO-8601 UTC timestamp for the last successful sync so runs can
window their Jira/Confluence queries to "what changed since last time".
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

STATE_FILE = Path(__file__).parent / ".sync_state.json"


def _load_state() -> dict:
    if not STATE_FILE.exists():
        return {}
    try:
        return json.loads(STATE_FILE.read_text()) or {}
    except (ValueError, json.JSONDecodeError):
        return {}


def load_last_sync() -> datetime | None:
    """Return the last successful sync datetime (UTC), or None if never run."""
    ts = _load_state().get("last_sync")
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts)
    except ValueError:
        return None


def save_last_sync(dt: datetime | None = None) -> None:
    """Write current UTC time (or supplied dt) as the last sync timestamp."""
    ts = (dt or datetime.now(timezone.utc)).isoformat()
    STATE_FILE.write_text(json.dumps({"last_sync": ts}, indent=2))
    print(f"[memory-sync] last_sync saved: {ts}")


def last_sync_display() -> str:
    dt = load_last_sync()
    return dt.isoformat() if dt else "never"
