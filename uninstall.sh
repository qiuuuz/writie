#!/usr/bin/env bash
# writie Safe Uninstaller for macOS & Linux (No Node.js needed)
# Usage: curl -fsSL https://raw.githubusercontent.com/qiuuuz/writie/main/uninstall.sh | bash
set -euo pipefail

WRITIE_SKILLS=(
  "karya-ilmiah-router"
  "literature-intelligence"
  "profesor-research-mentor"
  "skripsi-tesis-disertasi"
  "jurnal-prosiding-publikasi"
  "hibah-pkm-proposal"
  "makalah-buku-kebijakan"
  "presentasi-sidang-poster"
  "olah-data-riset"
  "paten-hki-komersialisasi"
  "beasiswa-karir-akademik"
  "etik-instrumen-riset"
  "tridharma-rps-publik"
  "pengabdian-kkn-mitra"
)

SKILL_ROOTS=(
  "$HOME/.agents/skills"
  "$HOME/.gemini/config/skills"
  "$HOME/.claude/skills"
  "$HOME/.cursor/skills"
  "$HOME/.codex/skills"
  "$HOME/.opencode/skills"
)

echo ""
echo "  writie — Uninstalling 14 specialist skills & global auto-trigger..."
echo "  ============================================"

REMOVED=0
for ROOT in "${SKILL_ROOTS[@]}"; do
  [[ -d "$ROOT" ]] || continue
  for SKILL in "${WRITIE_SKILLS[@]}"; do
    TARGET="$ROOT/$SKILL"
    if [[ -d "$TARGET" ]]; then
      rm -rf "$TARGET"
      echo "  [-] Removed $TARGET"
      REMOVED=$((REMOVED + 1))
    fi
  done
done

for RF in "$HOME/.gemini/GEMINI.md" "$HOME/.claude/CLAUDE.md" "$HOME/.codex/AGENTS.md"; do
  if [[ -f "$RF" ]] && grep -q "<!-- writie:start -->" "$RF"; then
    awk '/<!-- writie:start -->/{skip=1;next}/<!-- writie:end -->/{skip=0;next}!skip' "$RF" > "$RF.tmp"
    mv "$RF.tmp" "$RF"
    echo "  [-] Removed writie auto-trigger block from $RF"
  fi
done
if [[ -f "$HOME/.cursor/rules/writie.mdc" ]]; then
  rm -f "$HOME/.cursor/rules/writie.mdc"
  echo "  [-] Removed $HOME/.cursor/rules/writie.mdc"
fi

echo ""
if [[ "$REMOVED" -gt 0 ]]; then
  echo "  DONE! Removed $REMOVED writie skill folder(s). Other skills were left untouched."
else
  echo "  No global writie skills were found on this machine."
fi
echo ""
