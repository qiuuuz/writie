#!/usr/bin/env bash
# writie Zero-Node.js One-Line Installer for macOS & Linux
# Usage: curl -fsSL https://raw.githubusercontent.com/qiuuuz/writie/main/install.sh | bash
set -euo pipefail

echo ""
echo "  writie — Professor-Grade Scholarly AI Skills Installer"
echo "  ======================================================"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

echo "  [1/3] Downloading writie from GitHub (qiuuuz/writie)..."
curl -fsSL "https://github.com/qiuuuz/writie/archive/refs/heads/main.tar.gz" -o "$TMP_DIR/writie.tar.gz"

echo "  [2/3] Extracting all writie v3.0 specialist skills..."
tar -xzf "$TMP_DIR/writie.tar.gz" -C "$TMP_DIR"
SKILLS_SRC="$(find "$TMP_DIR" -maxdepth 2 -type d -name "skills" | head -n 1)"

if [[ -z "$SKILLS_SRC" || ! -d "$SKILLS_SRC" ]]; then
  echo "Error: skills directory not found in archive." >&2
  exit 1
fi

TARGETS=("$HOME/.agents/skills")
[[ -d "$HOME/.gemini" ]] && TARGETS+=("$HOME/.gemini/config/skills")
[[ -d "$HOME/.claude" ]] && TARGETS+=("$HOME/.claude/skills")
[[ -d "$HOME/.cursor" ]] && TARGETS+=("$HOME/.cursor/skills")
[[ -d "$HOME/.codex"  ]] && TARGETS+=("$HOME/.codex/skills")

echo "  [3/3] Copying skills to global AI agent directories..."
for DEST in "${TARGETS[@]}"; do
  mkdir -p "$DEST"
  for SKILL_PATH in "$SKILLS_SRC"/*; do
    [[ -d "$SKILL_PATH" ]] || continue
    SKILL_NAME="$(basename "$SKILL_PATH")"
    rm -rf "$DEST/$SKILL_NAME"
    cp -R "$SKILL_PATH" "$DEST/$SKILL_NAME"
  done
  echo "        -> Installed writie v3.0 skills to $DEST"
done

echo ""
echo "  SUCCESS! All 11 writie v3.0 skills are ready. Restart your AI agent session to use them."
echo ""
