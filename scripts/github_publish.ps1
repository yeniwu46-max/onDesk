# Publish to GitHub (run in your terminal after gh auth login)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

$RepoName = "desk-pet"
$User = gh api user -q .login 2>$null
if (-not $User) {
    Write-Host "Not logged in. Run: gh auth login"
    exit 1
}

Write-Host "GitHub user: $User"

$exists = gh repo view "$User/$RepoName" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Creating repo $User/$RepoName ..."
    gh repo create $RepoName --public --description "Q-version Windows desktop pet (PySide6)" --source=. --remote=origin --push
} else {
    Write-Host "Repo exists, pushing..."
    git remote remove origin 2>$null
    git remote add origin "https://github.com/$User/$RepoName.git"
    git push -u origin main
}

Write-Host "Done: https://github.com/$User/$RepoName"
