# Push desk_pet to GitHub (run after creating an empty repo on github.com)
# Usage:
#   powershell -ExecutionPolicy Bypass -File scripts\push_github.ps1 -RepoUrl https://github.com/yeniwu46-max/onDesk.git

param(
    [Parameter(Mandatory = $true)]
    [string]$RepoUrl
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

if (-not (Test-Path ".git")) {
    git init -b main
    git add .
    git commit -m "Initial commit: Q-version desktop pet (PySide6)"
}

$remote = git remote get-url origin 2>$null
if ($LASTEXITCODE -ne 0) {
    git remote add origin $RepoUrl
} else {
    git remote set-url origin $RepoUrl
}

git push -u origin main
Write-Host "Pushed to $RepoUrl"
