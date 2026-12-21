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
    "tridharma-rps-publik",
    "pengabdian-kkn-mitra"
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
Write-Host "  writie — Uninstalling 14 specialist skills & global auto-trigger..." -ForegroundColor White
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

# Cleanly strip ONLY the <!-- writie:start --> ... <!-- writie:end --> block from global rule files
foreach ($rf in @(
    (Join-Path $HOME ".gemini\GEMINI.md"),
    (Join-Path $HOME ".claude\CLAUDE.md"),
    (Join-Path $HOME ".codex\AGENTS.md")
)) {
    if (Test-Path $rf) {
        $raw = Get-Content -Path $rf -Raw -Encoding UTF8
        if ($raw -match "<!-- writie:start -->") {
            $cleaned = [regex]::Replace($raw, "(?s)\r?\n?<!-- writie:start -->.*?<!-- writie:end -->\r?\n?", "").TrimEnd()
            Set-Content -Path $rf -Value ($cleaned + "`n") -Encoding UTF8
            Write-Host "  [-] Removed writie auto-trigger block from $rf" -ForegroundColor Yellow
        }
    }
}
$cursorMdc = Join-Path $HOME ".cursor\rules\writie.mdc"
if (Test-Path $cursorMdc) {
    Remove-Item -Path $cursorMdc -Force
    Write-Host "  [-] Removed $cursorMdc" -ForegroundColor Yellow
}

Write-Host ""
if ($removedCount -gt 0) {
    Write-Host "  DONE! Removed $removedCount writie skill folder(s). Other skills were left untouched." -ForegroundColor Green
} else {
    Write-Host "  No global writie skills were found on this machine." -ForegroundColor Gray
}
Write-Host ""
