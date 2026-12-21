<#
.SYNOPSIS
    writie Zero-Node.js One-Line Installer for Windows PowerShell.
    Installs all 14 writie v4.1 specialist skills + tiny (~180-token) academic-only Global Rule trigger!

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

    Write-Host "  [2/4] Extracting all writie v4.1 specialist skills..."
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

    Write-Host "  [3/4] Copying skills to global AI agent directories..."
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

    # [4/4] Idempotently inject tiny (~180-token) academic-only auto-trigger into detected Global Rules
    $triggerFile = Join-Path $extractedRepo.FullName "rules\WRITIE-GLOBAL-TRIGGER.md"
    if (Test-Path $triggerFile) {
        Write-Host "  [4/4] Registering lightweight (~180-token) academic-only auto-trigger..."
        $block = (Get-Content -Path $triggerFile -Raw -Encoding UTF8).Trim()
        foreach ($ruleTarget in @(
            @{ Check = ".gemini"; File = ".gemini\GEMINI.md" },
            @{ Check = ".claude"; File = ".claude\CLAUDE.md" },
            @{ Check = ".codex";  File = ".codex\AGENTS.md" }
        )) {
            if (Test-Path (Join-Path $HOME $ruleTarget.Check)) {
                $rf = Join-Path $HOME $ruleTarget.File
                $existing = if (Test-Path $rf) { Get-Content -Path $rf -Raw -Encoding UTF8 } else { "" }
                $cleaned = [regex]::Replace($existing, "(?s)\r?\n?<!-- writie:start -->.*?<!-- writie:end -->\r?\n?", "").TrimEnd()
                $updated = if ($cleaned) { "$cleaned`n`n$block`n" } else { "$block`n" }
                Set-Content -Path $rf -Value $updated -Encoding UTF8
                Write-Host "        -> Auto-trigger active in $rf" -ForegroundColor Green
            }
        }
        if (Test-Path (Join-Path $HOME ".cursor")) {
            $cursorRules = Join-Path $HOME ".cursor\rules"
            New-Item -ItemType Directory -Force -Path $cursorRules | Out-Null
            $mdc = "---`ndescription: writie v4.1 academic-only auto-trigger (ignored for non-academic tasks)`nalwaysApply: true`n---`n`n$block`n"
            Set-Content -Path (Join-Path $cursorRules "writie.mdc") -Value $mdc -Encoding UTF8
            Write-Host "        -> Auto-trigger active in $cursorRules\writie.mdc" -ForegroundColor Green
        }
    }

    Write-Host ""
    Write-Host "  SUCCESS! All $($skillDirs.Count) writie v4.1 skills + auto-chat trigger are ready. Restart your AI agent session." -ForegroundColor Cyan
    Write-Host ""
}
finally {
    if (Test-Path $tempRoot) {
        Remove-Item -Path $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
