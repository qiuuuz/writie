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
echo "  writie — Uninstalling 6 specialist skills..."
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

echo ""
if [[ "$REMOVED" -gt 0 ]]; then
  echo "  DONE! Removed $REMOVED writie skill folder(s). Other skills were left untouched."
else
  echo "  No global writie skills were found on this machine."
fi
echo ""
