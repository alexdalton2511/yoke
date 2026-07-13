# ---------------------------------------------------------------------------
# VS Code: User settings / tasks / scripts
# ---------------------------------------------------------------------------

Write-Host ""
Write-Host "VS Code User Config - Symlink Setup" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

$SetupVsCode = Read-Host "Create VS Code User config symlinks? [y/N]"
if ($SetupVsCode -match '^[Yy]$') {
    $VsCodeUserDir = Join-Path $env:APPDATA "Code\User"
    $VsCodeScriptsDir = Join-Path $VsCodeUserDir "scripts"

    if (-not (Test-Path $VsCodeScriptsDir)) {
        New-Item -ItemType Directory -Path $VsCodeScriptsDir | Out-Null
    }

    function Symlink-VscodeFile($SourcePath, $DestPath) {
        $Name = Split-Path -Leaf $DestPath

        if (Test-Path $DestPath) {
            $Item = Get-Item $DestPath -Force
            if ($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
                $Target = $Item.Target
                if ($Target -eq $SourcePath) {
                    Write-Host "Already points to this repo: $Name" -ForegroundColor Green
                    return
                }
                Remove-Item $DestPath -Force
            }
            else {
                $BackupPath = "$DestPath.bak"
                if (Test-Path $BackupPath) {
                    $Timestamp = Get-Date -Format "yyyyMMddHHmmss"
                    $BackupPath = "$DestPath.bak.$Timestamp"
                }
                Move-Item -Path $DestPath -Destination $BackupPath -Force
                Write-Host "Backed up existing $Name -> $BackupPath" -ForegroundColor Yellow
            }
        }

        New-Item -ItemType SymbolicLink -Path $DestPath -Target $SourcePath | Out-Null
        Write-Host "Symlinked $Name" -ForegroundColor Green
    }

    $SourceCreateWorktree = Join-Path $RepoDir ".vscode\scripts\create_worktree.sh"
    $SourceRemoveWorktree = Join-Path $RepoDir ".vscode\scripts\remove_worktree.sh"
    $SourceTasks = Join-Path $RepoDir ".vscode\tasks.json"

    Symlink-VscodeFile $SourceCreateWorktree (Join-Path $VsCodeScriptsDir "create_worktree.sh")
    Symlink-VscodeFile $SourceRemoveWorktree (Join-Path $VsCodeScriptsDir "remove_worktree.sh")
    Symlink-VscodeFile $SourceTasks (Join-Path $VsCodeUserDir "tasks.json")

    Write-Host ""
    Write-Host "Verify with: Get-Item `"$VsCodeUserDir\tasks.json`" | Select-Object Target"
}
else {
    Write-Host ""
    Write-Host "Skipped VS Code config symlinks."
}
