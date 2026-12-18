<#
.SYNOPSIS
    writie Safe Uninstaller for Windows PowerShell (No Node.js needed).
    Removes ONLY the 6 writie specialist skills without touching any other installed skills.

.EXAMPLE
    irm https://raw.githubusercontent.com/qiuuuz/writie/main/uninstall.ps1 | iex
#>
$ErrorActionPreference = "Stop"

$writieSkills = @(
    "karya-ilmiah-router",
    "literature-intelligence",
    "profesor-research-mentor",
    "skripsi-tesis-disertasi",
    "jurnal-prosiding-publikasi",
    "hibah-pkm-proposal",
    "makalah-buku-kebijakan",
    "presentasi-sidang-poster",
    "olah-data-riset",
    "paten-hki-komersialisasi",
    "beasiswa-karir-akademik",
    "etik-instrumen-riset",
    "tridharma-rps-publik"
)

$skillRoots = @(
    (Join-Path $HOME ".agents\skills"),
    (Join-Path $HOME ".gemini\config\skills"),
    (Join-Path $HOME ".claude\skills"),
    (Join-Path $HOME ".cursor\skills"),
    (Join-Path $HOME ".codex\skills"),
    (Join-Path $HOME ".opencode\skills")
)

Write-Host ""
Write-Host "  writie — Uninstalling 6 specialist skills..." -ForegroundColor White
Write-Host "  ============================================" -ForegroundColor DarkGray

$removedCount = 0
foreach ($root in $skillRoots) {
    if (-not (Test-Path $root)) { continue }
    foreach ($skill in $writieSkills) {
        $target = Join-Path $root $skill
        if (Test-Path $target) {
            Remove-Item -Path $target -Recurse -Force
            Write-Host "  [-] Removed $target" -ForegroundColor Yellow
            $removedCount++
        }
    }
}

Write-Host ""
if ($removedCount -gt 0) {
    Write-Host "  DONE! Removed $removedCount writie skill folder(s). Other skills were left untouched." -ForegroundColor Green
} else {
    Write-Host "  No global writie skills were found on this machine." -ForegroundColor Gray
}
Write-Host ""
