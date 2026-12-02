<#
.SYNOPSIS
    Migrates/syncs shared assets, validates Markdown relative links & SKILL.md frontmatter,
    cleans superseded skill folders, and builds all standalone POSIX ZIP archives in dist/.
#>
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$repoRoot = Split-Path -Parent $PSScriptRoot
$skillsDir = Join-Path $repoRoot "skills"
$distDir = Join-Path $repoRoot "dist"

# 1. Migrate assets from legacy folders if still present
$legacySkripsi = Join-Path $skillsDir "skripsi-docx"
$legacyJurnal  = Join-Path $skillsDir "artikel-jurnal-docx"

$newThesis  = Join-Path $skillsDir "skripsi-tesis-disertasi"
$newJournal = Join-Path $skillsDir "jurnal-prosiding-publikasi"
$newGrant   = Join-Path $skillsDir "hibah-pkm-proposal"

foreach ($dir in @(
    (Join-Path $newThesis "references"),
    (Join-Path $newThesis "scripts"),
    (Join-Path $newJournal "references"),
    (Join-Path $newJournal "scripts"),
    (Join-Path $newGrant "scripts")
)) {
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
}

if (Test-Path $legacySkripsi) {
    $srcRecipes = Join-Path $legacySkripsi "references\docx-ooxml-recipes.md"
    $srcAudit   = Join-Path $legacySkripsi "scripts\audit_docx.py"
    if (Test-Path $srcRecipes) {
        Copy-Item $srcRecipes (Join-Path $newThesis "references\docx-ooxml-recipes.md") -Force
    }
    if (Test-Path $srcAudit) {
        Copy-Item $srcAudit (Join-Path $newThesis "scripts\audit_docx.py") -Force
        Copy-Item $srcAudit (Join-Path $newGrant "scripts\audit_docx.py") -Force
    }
    Remove-Item $legacySkripsi -Recurse -Force
    Write-Host "Migrated & removed legacy folder: skripsi-docx"
}

if (Test-Path $legacyJurnal) {
    foreach ($refName in @(
        "universal-principles.md",
        "international-standards.md",
        "potensia-template.md",
        "amplifier-template.md",
        "docx-ooxml-recipes.md"
    )) {
        $srcRef = Join-Path $legacyJurnal "references\$refName"
        if (Test-Path $srcRef) {
            Copy-Item $srcRef (Join-Path $newJournal "references\$refName") -Force
        }
    }
    $srcAuditJ = Join-Path $legacyJurnal "scripts\audit_docx.py"
    if (Test-Path $srcAuditJ) {
        Copy-Item $srcAuditJ (Join-Path $newJournal "scripts\audit_docx.py") -Force
    }
    Remove-Item $legacyJurnal -Recurse -Force
    Write-Host "Migrated & removed legacy folder: artikel-jurnal-docx"
}

# Keep shared audit_docx.py synchronized across the 3 document-building skills
$canonicalAudit = Join-Path $newThesis "scripts\audit_docx.py"
if (Test-Path $canonicalAudit) {
    Copy-Item $canonicalAudit (Join-Path $newJournal "scripts\audit_docx.py") -Force
    Copy-Item $canonicalAudit (Join-Path $newGrant "scripts\audit_docx.py") -Force
}

# 2. Validate frontmatter and relative links inside every skill
$linkRegex = [regex]'\[[^\]]+\]\((?!https?:|mailto:|#)([^)]+)\)'
foreach ($skillFolder in Get-ChildItem -Path $skillsDir -Directory) {
    $skillMd = Join-Path $skillFolder.FullName "SKILL.md"
    if (-not (Test-Path $skillMd)) {
        throw "Missing SKILL.md in $($skillFolder.FullName)"
    }
    $raw = Get-Content -Path $skillMd -Raw
    if ($raw -notmatch '(?s)^---\r?\nname:\s*\S+.*?description:\s*\S+.*?---') {
        throw "Invalid YAML frontmatter in $skillMd"
    }

    foreach ($mdFile in Get-ChildItem -Path $skillFolder.FullName -Recurse -Filter "*.md") {
        $content = Get-Content -Path $mdFile.FullName -Raw
        foreach ($m in $linkRegex.Matches($content)) {
            $relTarget = ($m.Groups[1].Value -split '#')[0].Trim()
            if ($relTarget) {
                $resolved = Join-Path $mdFile.DirectoryName $relTarget
                if (-not (Test-Path $resolved)) {
                    throw "Broken relative link '$relTarget' in $($mdFile.FullName)"
                }
            }
        }
    }
}
Write-Host "Validated YAML frontmatter and all relative Markdown links: PASS"

# 3. Clean & rebuild dist/*.zip with POSIX forward slashes
if (Test-Path $distDir) {
    Get-ChildItem -Path $distDir -Filter "*.zip" | Remove-Item -Force
} else {
    New-Item -ItemType Directory -Path $distDir | Out-Null
}

foreach ($skillFolder in Get-ChildItem -Path $skillsDir -Directory | Sort-Object Name) {
    $zipPath = Join-Path $distDir "$($skillFolder.Name).zip"
    $zip = [System.IO.Compression.ZipFile]::Open($zipPath, [System.IO.Compression.ZipArchiveMode]::Create)
    try {
        $files = Get-ChildItem -Path $skillFolder.FullName -Recurse -File | Sort-Object FullName
        foreach ($file in $files) {
            $relPath = $file.FullName.Substring($skillFolder.FullName.Length + 1).Replace('\', '/')
            [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile(
                $zip,
                $file.FullName,
                $relPath,
                [System.IO.Compression.CompressionLevel]::Optimal
            ) | Out-Null
        }
    }
    finally {
        $zip.Dispose()
    }
    Write-Host "Built $zipPath ($($files.Count) files)"
}
