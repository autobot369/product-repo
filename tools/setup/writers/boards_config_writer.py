"""
boards_config_writer.py — writes tools/bmm/config-boards.yaml (the project/board/
space mapping) using ruamel.yaml so the file's guiding comments are preserved.

Rebuilds the `jira_projects` and `confluence_spaces` sections from wizard input,
and repoints `epic_resolution.source_project` at the default project. Fields the
wizard doesn't collect (issue_types, board type/name, notes) keep sensible
defaults or their prior values.
"""
from __future__ import annotations

import pathlib

from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap, CommentedSeq

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
BOARDS_PATH = REPO_ROOT / "tools" / "bmm" / "config-boards.yaml"

_yaml = YAML()
_yaml.preserve_quotes = True
_yaml.width = 4096


def _load() -> CommentedMap:
    if BOARDS_PATH.exists():
        with open(BOARDS_PATH, encoding="utf-8") as f:
            return _yaml.load(f)
    return CommentedMap()


def write_boards_config(
    projects: list[dict],
    spaces: list[dict],
    default_project: str,
) -> None:
    """
    projects: [{"key", "board_id", "summary", "confluence_space"}]
    spaces:   [{"key", "name", "summary", "prd_parent_page_id"}]
    default_project: project key used for epic_resolution.source_project
    """
    data = _load()

    # epic_resolution.source_project → default project
    er = data.get("epic_resolution")
    if isinstance(er, dict) and default_project:
        er["source_project"] = default_project
        if "jql_template" in er and isinstance(er["jql_template"], str):
            er["jql_template"] = (
                f'project = {default_project} AND issuetype = Epic '
                f'AND summary ~ "{{initiative_keywords}}" ORDER BY created DESC'
            )

    # jira_projects — rebuild
    jira_projects = CommentedMap()
    for p in projects:
        key = p["key"]
        entry = CommentedMap()
        entry["name"] = key
        entry["summary"] = p.get("summary", "") or f"{key} project."
        entry["confluence_space"] = p.get("confluence_space", "") or (spaces[0]["key"] if spaces else "")
        entry["issue_types"] = CommentedSeq(["Epic", "Story", "Task", "Bug"])
        board = CommentedMap()
        raw_id = str(p.get("board_id", "")).strip()
        board["id"] = int(raw_id) if raw_id.isdigit() else raw_id
        board["name"] = f"{key} Sprint Board"
        board["type"] = "scrum"
        board["default"] = True
        entry["boards"] = CommentedSeq([board])
        jira_projects[key] = entry
    data["jira_projects"] = jira_projects

    # confluence_spaces — rebuild
    confluence_spaces = CommentedMap()
    for s in spaces:
        key = s["key"]
        entry = CommentedMap()
        entry["space_key"] = key
        entry["space_name"] = s.get("name", "") or key
        entry["summary"] = s.get("summary", "") or f"{key} space."
        entry["jira_projects"] = CommentedSeq([p["key"] for p in projects])
        entry["prd_parent_page_id"] = s.get("prd_parent_page_id", "") or ""
        entry["prd_parent_page_title"] = ""
        confluence_spaces[key] = entry
    data["confluence_spaces"] = confluence_spaces

    with open(BOARDS_PATH, "w", encoding="utf-8") as f:
        _yaml.dump(data, f)
