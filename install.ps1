<#
.SYNOPSIS
    writie Zero-Node.js One-Line Installer for Windows PowerShell.
    Installs all 6 writie specialist skills globally without requiring Node.js, npm/npx, or Git!

.EXAMPLE
    irm https://raw.githubusercontent.com/qiuuuz/writie/main/install.ps1 | iex
#>
$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "  writie — Professor-Grade Scholarly AI Skills Installer" -ForegroundColor White
Write-Host "  ======================================================" -ForegroundColor DarkGray

$zipUrl = "https://github.com/qiuuuz/writie/archive/refs/heads/main.zip"
$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("writie-install-" + [Guid]::NewGuid().ToString("N").Substring(0, 8))
$zipFile = Join-Path $tempRoot "writie.zip"

New-Item -ItemType Directory -Force -Path $tempRoot | Out-Null

try {
    Write-Host "  [1/3] Downloading writie from GitHub (qiuuuz/writie)..."
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri $zipUrl -OutFile $zipFile -UseBasicParsing

    Write-Host "  [2/3] Extracting all writie v3.0 specialist skills..."
    Expand-Archive -Path $zipFile -DestinationPath $tempRoot -Force
    $extractedRepo = Get-ChildItem -Path $tempRoot -Directory | Select-Object -First 1
    $skillsSource = Join-Path $extractedRepo.FullName "skills"

    if (-not (Test-Path $skillsSource)) {
        throw "Skills folder not found in downloaded archive."
    }

    # Install to Universal (.agents) + detected AI agent global skill directories
    $targets = @(
        (Join-Path $HOME ".agents\skills")
    )
    foreach ($agentRoot in @(
        @{ Check = ".gemini"; Target = ".gemini\config\skills" },
        @{ Check = ".claude"; Target = ".claude\skills" },
        @{ Check = ".cursor"; Target = ".cursor\skills" },
        @{ Check = ".codex";  Target = ".codex\skills" }
    )) {
        if (Test-Path (Join-Path $HOME $agentRoot.Check)) {
            $targets += (Join-Path $HOME $agentRoot.Target)
        }
    }

    Write-Host "  [3/3] Copying skills to global AI agent directories..."
    $skillDirs = Get-ChildItem -Path $skillsSource -Directory
    foreach ($destRoot in ($targets | Select-Object -Unique)) {
        New-Item -ItemType Directory -Force -Path $destRoot | Out-Null
        foreach ($s in $skillDirs) {
            $destSkill = Join-Path $destRoot $s.Name
            if (Test-Path $destSkill) { Remove-Item -Path $destSkill -Recurse -Force }
            Copy-Item -Path $s.FullName -Destination $destSkill -Recurse -Force
        }
        Write-Host "        -> Installed $($skillDirs.Count) skills to $destRoot" -ForegroundColor Green
    }

    Write-Host ""
    Write-Host "  SUCCESS! All $($skillDirs.Count) writie v3.0 skills are ready. Restart your AI agent session to use them." -ForegroundColor Cyan
    Write-Host ""
}
finally {
    if (Test-Path $tempRoot) {
        Remove-Item -Path $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
