#Requires -Version 5.1
$ErrorActionPreference = "Stop"

$RepoDir = Split-Path -Parent $PSScriptRoot
$CopilotDir = Join-Path $env:USERPROFILE ".copilot"

$Items = @(
    @{ Name = "skills"; Target = (Join-Path $RepoDir "skills") },
    @{ Name = "instructions"; Target = (Join-Path $RepoDir "instructions") },
    @{ Name = "copilot-instructions.md"; Target = (Join-Path $RepoDir "instructions\copilot.instructions.md") }
)

Write-Host "Yoke Agentic Workflows - Copilot Setup" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "This script creates the following symlinks inside ~/.copilot:"
foreach ($item in $Items) {
    Write-Host "  - $($item.Name) → $($item.Target)"
}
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

function Ensure-CopilotDir {
    if (Test-Path $CopilotDir) {
        $Item = Get-Item $CopilotDir -Force
        if ($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            $Target = $Item.Target
            if ($Target -eq $RepoDir) {
                Write-Host "~/.copilot is currently symlinked to this repo. Converting to managed directory..."
                Remove-Item $CopilotDir -Force
                New-Item -ItemType Directory -Path $CopilotDir | Out-Null
            }
            else {
                Write-Host "ERROR: ~/.copilot is a symlink to: $Target" -ForegroundColor Red
                Write-Host "Remove it manually and re-run this script."
                exit 1
            }
        }
        elseif (-not $Item.PSIsContainer) {
            Write-Host "ERROR: ~/.copilot exists but is not a directory." -ForegroundColor Red
            Write-Host "Remove it manually and re-run this script."
            exit 1
        }
    }
    else {
        New-Item -ItemType Directory -Path $CopilotDir | Out-Null
    }
}

function Backup-Item($Name) {
    $Source = Join-Path $CopilotDir $Name
    $Backup = Join-Path $CopilotDir "$Name.bak"
    if (Test-Path $Backup) {
        $Timestamp = Get-Date -Format "yyyyMMddHHmmss"
        $Backup = Join-Path $CopilotDir "$Name.bak.$Timestamp"
    }
    Move-Item -Path $Source -Destination $Backup -Force
    Write-Host "  Backed up existing $Name → $Backup"
}

function Link-Item($Name, $Target) {
    $Link = Join-Path $CopilotDir $Name

    if (Test-Path $Link) {
        $Item = Get-Item $Link -Force
        if ($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            if ($Item.Target -eq $Target) {
                Write-Host "  ✓ $Name already symlinked correctly" -ForegroundColor Green
                return
            }
            Write-Host "  $Name is symlinked elsewhere; replacing..."
            Remove-Item $Link -Force
        }
        else {
            Backup-Item $Name
        }
    }

    New-Item -ItemType SymbolicLink -Path $Link -Target $Target | Out-Null
    Write-Host "  ✓ Symlinked $Name → $Target" -ForegroundColor Green
}

$SetupCopilot = Read-Host "Create/update Copilot symlinks in ~/.copilot? [y/N]"
if ($SetupCopilot -notmatch '^[Yy]$') {
    Write-Host ""
    Write-Host "Skipped Copilot setup."
    exit 0
}

Ensure-CopilotDir

foreach ($item in $Items) {
    Link-Item $item.Name $item.Target
}

Write-Host ""
Write-Host "Done. Verify with: Get-ChildItem ~/.copilot"
