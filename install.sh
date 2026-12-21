#!/usr/bin/env bash
# writie Zero-Node.js One-Line Installer for macOS & Linux
# Usage: curl -fsSL https://raw.githubusercontent.com/qiuuuz/writie/main/install.sh | bash
set -euo pipefail

echo ""
echo "  writie — Professor-Grade Scholarly AI Skills Installer"
echo "  ======================================================"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

echo "  [1/4] Downloading writie from GitHub (qiuuuz/writie)..."
curl -fsSL "https://github.com/qiuuuz/writie/archive/refs/heads/main.tar.gz" -o "$TMP_DIR/writie.tar.gz"

echo "  [2/4] Extracting all writie v4.1 specialist skills..."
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

echo "  [3/4] Copying skills to global AI agent directories..."
for DEST in "${TARGETS[@]}"; do
  mkdir -p "$DEST"
  for SKILL_PATH in "$SKILLS_SRC"/*; do
    [[ -d "$SKILL_PATH" ]] || continue
    SKILL_NAME="$(basename "$SKILL_PATH")"
    rm -rf "$DEST/$SKILL_NAME"
    cp -R "$SKILL_PATH" "$DEST/$SKILL_NAME"
  done
  echo "        -> Installed 14 writie v4.1 skills to $DEST"
done

TRIGGER_FILE="$(dirname "$SKILLS_SRC")/rules/WRITIE-GLOBAL-TRIGGER.md"
if [[ -f "$TRIGGER_FILE" ]]; then
  echo "  [4/4] Registering lightweight (~180-token) academic-only auto-trigger..."
  inject_rule() {
    local RF="$1"
    touch "$RF"
    awk '/<!-- writie:start -->/{skip=1;next}/<!-- writie:end -->/{skip=0;next}!skip' "$RF" > "$RF.tmp"
    printf "\n" >> "$RF.tmp"
    cat "$TRIGGER_FILE" >> "$RF.tmp"
    mv "$RF.tmp" "$RF"
    echo "        -> Auto-trigger active in $RF"
  }
  [[ -d "$HOME/.gemini" ]] && inject_rule "$HOME/.gemini/GEMINI.md"
  [[ -d "$HOME/.claude" ]] && inject_rule "$HOME/.claude/CLAUDE.md"
  [[ -d "$HOME/.codex"  ]] && inject_rule "$HOME/.codex/AGENTS.md"
  if [[ -d "$HOME/.cursor" ]]; then
    mkdir -p "$HOME/.cursor/rules"
    {
      printf -- "---\ndescription: writie v4.1 academic-only auto-trigger (ignored for non-academic tasks)\nalwaysApply: true\n---\n\n"
      cat "$TRIGGER_FILE"
    } > "$HOME/.cursor/rules/writie.mdc"
    echo "        -> Auto-trigger active in $HOME/.cursor/rules/writie.mdc"
  fi
fi

echo ""
echo "  SUCCESS! All 14 writie v4.1 skills + auto-chat trigger are ready. Restart your AI agent session."
echo ""
