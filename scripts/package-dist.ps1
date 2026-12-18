<#
.SYNOPSIS
    Syncs shared verification scripts & OOXML recipes across document skills,
    validates YAML frontmatter & Markdown relative links, rebuilds dist/*.zip
    and writie-web/downloads/*.zip, and optionally syncs installed local agent skills.
#>
param(
    [switch]$SyncLocal
)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$repoRoot = Split-Path -Parent $PSScriptRoot
$skillsDir = Join-Path $repoRoot "skills"
$distDir = Join-Path $repoRoot "dist"
$webDownloadsDir = Join-Path $repoRoot "writie-web\downloads"

# 1. Sync shared scripts (academic_sloplint.py, audit_docx.py) & references
$masterThesis = Join-Path $skillsDir "skripsi-tesis-disertasi"
$canonicalSloplint = Join-Path $masterThesis "scripts\academic_sloplint.py"
$canonicalAudit    = Join-Path $masterThesis "scripts\audit_docx.py"
$canonicalRecipes  = Join-Path $masterThesis "references\docx-ooxml-recipes.md"
$canonicalLawIslam = Join-Path $masterThesis "references\law-and-islamic-studies.md"

foreach ($docSkill in @(
    "jurnal-prosiding-publikasi",
    "hibah-pkm-proposal",
    "makalah-buku-kebijakan",
    "paten-hki-komersialisasi",
    "beasiswa-karir-akademik",
    "etik-instrumen-riset",
    "tridharma-rps-publik"
)) {
    $sRoot = Join-Path $skillsDir $docSkill
    $sScripts = Join-Path $sRoot "scripts"
    $sRefs    = Join-Path $sRoot "references"
    New-Item -ItemType Directory -Force -Path $sScripts, $sRefs | Out-Null

    Copy-Item $canonicalSloplint (Join-Path $sScripts "academic_sloplint.py") -Force
    Copy-Item $canonicalAudit    (Join-Path $sScripts "audit_docx.py") -Force
    Copy-Item $canonicalRecipes  (Join-Path $sRefs "docx-ooxml-recipes.md") -Force
}
Copy-Item $canonicalLawIslam (Join-Path $skillsDir "makalah-buku-kebijakan\references\law-and-islamic-studies.md") -Force
Copy-Item $canonicalSloplint (Join-Path $skillsDir "profesor-research-mentor\scripts\academic_sloplint.py") -Force
Copy-Item (Join-Path $repoRoot "scripts\writie_check.py") (Join-Path $skillsDir "karya-ilmiah-router\scripts\writie_check.py") -Force

# 2. Validate YAML frontmatter & Markdown relative links inside all skills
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
Write-Host "Validated YAML frontmatter and all relative Markdown links across all skills: PASS"

# 3. Rebuild dist/*.zip and copy to writie-web/downloads/
New-Item -ItemType Directory -Force -Path $distDir | Out-Null
Get-ChildItem -Path $distDir -Filter "*.zip" | Remove-Item -Force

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

if (Test-Path (Join-Path $repoRoot "writie-web")) {
    New-Item -ItemType Directory -Force -Path $webDownloadsDir | Out-Null
    Get-ChildItem -Path $webDownloadsDir -Filter "*.zip" | Remove-Item -Force
    Copy-Item (Join-Path $distDir "*.zip") $webDownloadsDir -Force
    Write-Host "Synced all .zip archives to writie-web/downloads/"
}

# 4. Optional: Sync directly to local global AI agent directories so changes take effect immediately
if ($SyncLocal) {
    $targets = @((Join-Path $HOME ".agents\skills"))
    foreach ($agent in @(
        @{ Check = ".gemini"; Target = ".gemini\config\skills" },
        @{ Check = ".claude"; Target = ".claude\skills" },
        @{ Check = ".cursor"; Target = ".cursor\skills" },
        @{ Check = ".codex";  Target = ".codex\skills" }
    )) {
        if (Test-Path (Join-Path $HOME $agent.Check)) {
            $targets += (Join-Path $HOME $agent.Target)
        }
    }
    foreach ($destRoot in ($targets | Select-Object -Unique)) {
        New-Item -ItemType Directory -Force -Path $destRoot | Out-Null
        foreach ($s in Get-ChildItem -Path $skillsDir -Directory) {
            $destSkill = Join-Path $destRoot $s.Name
            if (Test-Path $destSkill) { Remove-Item -Path $destSkill -Recurse -Force }
            Copy-Item -Path $s.FullName -Destination $destSkill -Recurse -Force
        }
        Write-Host "Synced $($skillFoldersCount = (Get-ChildItem -Path $skillsDir -Directory).Count; $skillFoldersCount) skills locally to $destRoot"
    }
}
