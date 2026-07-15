#!/usr/bin/env bash
# Installe un hook post-commit Git qui déclenche l'agent de documentation.
# Usage : bash scripts/install_git_hook.sh

set -euo pipefail

HOOK_DIR="$(git rev-parse --git-dir)/hooks"
HOOK_PATH="${HOOK_DIR}/post-commit"

if [ -f "$HOOK_PATH" ]; then
    echo "Un hook post-commit existe déjà : $HOOK_PATH"
    echo "Supprimez-le d'abord ou fusionnez manuellement."
    exit 1
fi

cat > "$HOOK_PATH" << 'EOF'
#!/usr/bin/env bash
# Hook post-commit Living Docs Agent
set -euo pipefail
docagent update --repo . --base HEAD~1 --head HEAD
EOF

chmod +x "$HOOK_PATH"
echo "Hook installé : $HOOK_PATH"
