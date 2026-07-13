#Requires -Version 5.1
$ErrorActionPreference = "Stop"

$RepoDir = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if (-not $RepoDir) {
    $RepoDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
}
$CopilotDir = Join-Path $env:USERPROFILE ".copilot"

Write-Host "EGL Agentic Workflows - Copilot Setup" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "This script symlinks ~/.copilot -> $RepoDir"
Write-Host ""

# Check if Developer Mode is enabled (required for symlinks without admin)
$DevMode = $false
try {
    $RegPath = "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\AppModelUnlock"
    if (Test-Path $RegPath) {
        $Value = Get-ItemProperty -Path $RegPath -Name "AllowDevelopmentWithoutDevLicense" -ErrorAction SilentlyContinue
        if ($Value.AllowDevelopmentWithoutDevLicense -eq 1) {
            $DevMode = $true
        }
    }
}
catch {}

$IsAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $DevMode -and -not $IsAdmin) {
    Write-Host "ERROR: Creating symlinks on Windows requires either:" -ForegroundColor Red
    Write-Host "  - Developer Mode enabled (Settings > Update & Security > For developers)" -ForegroundColor Yellow
    Write-Host "  - Running this script as Administrator" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Enable Developer Mode and re-run this script."
    exit 1
}

# Check if symlink already points to this repo
if (Test-Path $CopilotDir) {
    $Item = Get-Item $CopilotDir -Force
    if ($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        $Target = $Item.Target
        if ($Target -eq $RepoDir) {
            Write-Host "Already points to this repo. Nothing to do." -ForegroundColor Green
            exit 0
        }
        Write-Host "~/.copilot is a symlink pointing to: $Target"
        Write-Host ""
    }
}

if (Test-Path $CopilotDir) {
    Write-Host "~/.copilot already exists."
    Write-Host ""
    Write-Host "Choose an option:"
    Write-Host "  1) Backup and replace - move ~/.copilot to ~/.copilot.bak and create symlink"
    Write-Host "  2) Migrate content - migrate your files into this repo, create symlink, then exit"
    Write-Host "  3) Exit - abort with no changes"
    Write-Host ""
    $Choice = Read-Host "Enter choice [1/2/3]"

    switch ($Choice) {
        "1" {
            $BackupDir = Join-Path $env:USERPROFILE ".copilot.bak"
            if (Test-Path $BackupDir) {
                $Timestamp = Get-Date -Format "yyyyMMddHHmmss"
                $BackupDir = Join-Path $env:USERPROFILE ".copilot.bak.$Timestamp"
            }
            Write-Host ""
            Write-Host "Moving ~/.copilot -> $BackupDir"
            Move-Item -Path $CopilotDir -Destination $BackupDir -Force
            Write-Host "Backup created at: $BackupDir" -ForegroundColor Green
        }
        "2" {
            Write-Host ""
            Write-Host "Migrating content from ~/.copilot into this repo..." -ForegroundColor Yellow
            Write-Host ""

            $Migrated = 0

            # Migrate skills
            $SkillsSource = Join-Path $CopilotDir "skills"
            $SkillsDest = Join-Path $RepoDir "skills"
            if (Test-Path $SkillsSource) {
                Get-ChildItem -Path $SkillsSource -Directory | ForEach-Object {
                    $DestDir = Join-Path $SkillsDest $_.Name
                    if (Test-Path $DestDir) {
                        Write-Host "  SKIP (already exists): skills/$($_.Name)"
                    }
                    else {
                        Copy-Item -Recurse -Path $_.FullName -Destination $DestDir
                        Write-Host "  COPIED: skills/$($_.Name)"
                        $Migrated++
                    }
                }
            }

            # Migrate agents
            $AgentsSource = Join-Path $CopilotDir "agents"
            $AgentsDest = Join-Path $RepoDir "agents"
            if (Test-Path $AgentsSource) {
                if (-not (Test-Path $AgentsDest)) { New-Item -ItemType Directory -Path $AgentsDest | Out-Null }
                Get-ChildItem -Path $AgentsSource -File | ForEach-Object {
                    $DestFile = Join-Path $AgentsDest $_.Name
                    if (Test-Path $DestFile) {
                        Write-Host "  SKIP (already exists): agents/$($_.Name)"
                    }
                    else {
                        Copy-Item -Path $_.FullName -Destination $DestFile
                        Write-Host "  COPIED: agents/$($_.Name)"
                        $Migrated++
                    }
                }
            }

            # Migrate ide directory
            $IdeSource = Join-Path $CopilotDir "ide"
            $IdeDest = Join-Path $RepoDir "ide"
            if (Test-Path $IdeSource) {
                if (Test-Path $IdeDest) {
                    Write-Host "  SKIP (already exists): ide/"
                }
                else {
                    Copy-Item -Recurse -Path $IdeSource -Destination $IdeDest
                    Write-Host "  COPIED: ide/"
                    $Migrated++
                }
            }

            Write-Host ""
            if ($Migrated -gt 0) {
                Write-Host "Migrated $Migrated item(s). Review with: git status" -ForegroundColor Green
                Write-Host "Commit on a branch and open a PR to share with the team."
            }
            else {
                Write-Host "Nothing new to migrate."
            }

            Write-Host ""
            Write-Host "Now replacing ~/.copilot with symlink..."
            $BackupDir = Join-Path $env:USERPROFILE ".copilot.bak"
            if (Test-Path $BackupDir) {
                $Timestamp = Get-Date -Format "yyyyMMddHHmmss"
                $BackupDir = Join-Path $env:USERPROFILE ".copilot.bak.$Timestamp"
            }
            Move-Item -Path $CopilotDir -Destination $BackupDir -Force
            Write-Host "Original backed up to: $BackupDir" -ForegroundColor Green
        }
        default {
            Write-Host "Exiting without changes."
            exit 0
        }
    }
}

$SetupCopilot = Read-Host "Create Copilot symlink ~/.copilot -> $RepoDir? [y/N]"
if ($SetupCopilot -match '^[Yy]$') {
    New-Item -ItemType SymbolicLink -Path $CopilotDir -Target $RepoDir | Out-Null
    Write-Host ""
    Write-Host "Symlink created: ~/.copilot -> $RepoDir" -ForegroundColor Green
    Write-Host ""
    Write-Host "Verify with: Get-Item ~/.copilot | Select-Object Target"
}
else {
    Write-Host ""
    Write-Host "Skipped Copilot symlink."
}
