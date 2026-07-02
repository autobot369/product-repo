#!/usr/bin/env bash
# install-hooks.sh — install the local git pre-commit leak-scan hook.
# Run once after cloning:  bash tools/install-hooks.sh
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HOOK="$REPO_ROOT/.git/hooks/pre-commit"

cat > "$HOOK" <<'EOF'
#!/usr/bin/env bash
# Block commits that introduce organisation-specific content.
exec bash "$(git rev-parse --show-toplevel)/tools/leak-scan.sh" --staged
EOF

chmod +x "$HOOK"
echo "✅ pre-commit leak-scan hook installed at .git/hooks/pre-commit"
