# Cursor IDE Configuration

Cursor-specific rules for this workspace live here.

- `.cursorrules` — AI rules for Cursor. It is a thin pointer that mirrors
  `.agent/agent.md` (the tool-neutral source of truth). Keep the two in sync: when
  `.agent/agent.md` changes materially, update `.cursorrules` to match.

The agent configuration itself (system prompt, role personas, skills, MCP
guidelines) is intentionally kept in `.agent/`, not here, so every AI tool —
Claude Code, Cursor, or others — reads from one source.
