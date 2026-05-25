#!/bin/bash
# Installs the repository's git hooks into .git/hooks/.

REPO_ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
HOOKS_SRC="$REPO_ROOT/hooks"
HOOKS_DST="$REPO_ROOT/.git/hooks"

ln -sf "$HOOKS_SRC/pre-commit" "$HOOKS_DST/pre-commit"
chmod +x "$HOOKS_SRC/pre-commit"
echo "Installed hooks: pre-commit"
