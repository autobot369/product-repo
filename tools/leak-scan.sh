#!/usr/bin/env bash
# leak-scan.sh — guard the public skeleton against organisation-specific leaks.
#
# Scans tracked files for patterns that indicate private/company content has
# crept into the public repo (real tenant URLs, internal IDs, personal names,
# vendor jargon). Exits non-zero on any match so it can gate CI and commits.
#
# Usage:
#   tools/leak-scan.sh              # scan tracked files (default)
#   tools/leak-scan.sh --staged     # scan only staged files (pre-commit)
#
# Tune PATTERNS below when adopting this skeleton for your own org: the goal is
# to catch YOUR internal identifiers before they ship, not just the originals.

set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

# ── Patterns that must never appear in the public skeleton ──────────────────
# Extended-regex, case-insensitive. These are deliberately SPECIFIC to real
# private markers so they don't false-positive on the generic placeholders the
# skeleton legitimately ships (e.g. "your-org.atlassian.net", "SQUAD1", "TEAM").
# When adopting this skeleton, swap these for YOUR org's concrete identifiers.
PATTERNS=(
  'sephora'                                 # company name
  '@sephora\.[a-z]+'                         # internal email domain
  'sephora-asia\.atlassian\.net'             # concrete Atlassian tenant
  'sea-codebase-intelligence'                # private MCP server name
  'customfield_[0-9]+'                       # instance-specific Jira custom fields
  '\bShiv\b'                                 # maintainer's real name
  '\b(adyen|commercetools)\b'                # vendor names from private content
  '\b(cart|order|payment|purchase)-ms\b'     # internal microservice names
  '\bFUEL-[0-9]+\b'                          # internal Jira issue keys
  'GOOGLE_SERVICE_ACCOUNT_JSON'              # GCP/Vertex plumbing not used publicly
  'TEAMS_WEBHOOK_URL'                        # internal Teams webhook
)

MODE="tracked"
[[ "${1:-}" == "--staged" ]] && MODE="staged"

if [[ "$MODE" == "staged" ]]; then
  LIST_CMD='git diff --cached --name-only --diff-filter=ACM'
else
  LIST_CMD='git ls-files'
fi

# Collect scannable files (portable to bash 3.2 — no mapfile), dropping the
# self-referential paths that legitimately contain the patterns.
FILTERED=()
while IFS= read -r f; do
  case "$f" in
    tools/leak-scan.sh|.github/workflows/leak-scan.yml) continue ;;
  esac
  [[ -f "$f" ]] && FILTERED+=("$f")
done < <(eval "$LIST_CMD")

[[ ${#FILTERED[@]} -eq 0 ]] && { echo "leak-scan: no files to scan."; exit 0; }

FOUND=0
for pat in "${PATTERNS[@]}"; do
  # -I skips binary files; -n gives line numbers.
  if hits=$(grep -InE -- "$pat" "${FILTERED[@]}" 2>/dev/null); then
    echo "❌ leak-scan: pattern '$pat' matched:"
    echo "$hits" | sed 's/^/    /'
    FOUND=1
  fi
done

if [[ $FOUND -ne 0 ]]; then
  echo
  echo "leak-scan FAILED — private/org-specific content detected above."
  echo "Replace with generic placeholders before committing to the public repo."
  exit 1
fi

echo "✅ leak-scan passed (${#FILTERED[@]} files, ${#PATTERNS[@]} patterns)."
