#Requires -Version 5.1
$ErrorActionPreference = "Stop"

$RepoDir = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if (-not $RepoDir) {
    $RepoDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
}
$PluginDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\yoke"

$Items = @("plugin.json", "skills", "rules")

Write-Host "Yoke Agentic Workflows - Antigravity Plugin Setup" -ForegroundColor Cyan
Write-Host "=================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "This script creates the following symlinks inside ~/.gemini/config/plugins/yoke:"
foreach ($item in $Items) {
    Write-Host "  - $item → $RepoDir\$item"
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

function Ensure-PluginDir {
    if (Test-Path $PluginDir) {
        $Item = Get-Item $PluginDir -Force
        if ($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            $Target = $Item.Target
            if ($Target -eq $RepoDir) {
                Write-Host "~/.gemini/config/plugins/yoke is currently symlinked to this repo. Converting to managed directory..."
                Remove-Item $PluginDir -Force
                New-Item -ItemType Directory -Path $PluginDir | Out-Null
            }
            else {
                Write-Host "ERROR: ~/.gemini/config/plugins/yoke is a symlink to: $Target" -ForegroundColor Red
                Write-Host "Remove it manually and re-run this script."
                exit 1
            }
        }
        elseif (-not $Item.PSIsContainer) {
            Write-Host "ERROR: ~/.gemini/config/plugins/yoke exists but is not a directory." -ForegroundColor Red
            Write-Host "Remove it manually and re-run this script."
            exit 1
        }
    }
    else {
        New-Item -ItemType Directory -Path $PluginDir | Out-Null
    }
}

function Backup-Item($Name) {
    $Source = Join-Path $PluginDir $Name
    $Backup = Join-Path $PluginDir "$Name.bak"
    if (Test-Path $Backup) {
        $Timestamp = Get-Date -Format "yyyyMMddHHmmss"
        $Backup = Join-Path $PluginDir "$Name.bak.$Timestamp"
    }
    Move-Item -Path $Source -Destination $Backup -Force
    Write-Host "  Backed up existing $Name → $Backup"
}

function Link-Item($Name) {
    $Target = Join-Path $RepoDir $Name
    $Link = Join-Path $PluginDir $Name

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

$SetupAntigravity = Read-Host "Create/update Antigravity plugin symlinks in ~/.gemini/config/plugins/yoke? [y/N]"
if ($SetupAntigravity -notmatch '^[Yy]$') {
    Write-Host ""
    Write-Host "Skipped Antigravity setup."
    exit 0
}

Ensure-PluginDir

foreach ($item in $Items) {
    Link-Item $item
}

Write-Host ""
Write-Host "Done. Verify with: Get-ChildItem ~/.gemini/config/plugins/yoke"
