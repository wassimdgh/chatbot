param(
    [string]$RemoteUrl
)

# Usage: .\scripts\push_to_github.ps1 -RemoteUrl "https://github.com/you/repo.git"
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Error "Git is not installed or not in PATH. Install Git for Windows first: https://git-scm.com/download/win"
    exit 1
}

# Determine project root as the parent of the scripts directory
$scriptPath = $MyInvocation.MyCommand.Definition
$scriptDir = Split-Path -Path $scriptPath -Parent
$projectRoot = Split-Path -Path $scriptDir -Parent

Write-Host "Project root will be: $projectRoot"
Set-Location -Path $projectRoot

if (-not (Test-Path -Path (Join-Path $projectRoot '.git'))) {
    Write-Host "Initializing git repository in $projectRoot"
    git init
} else {
    Write-Host ".git already exists in $projectRoot"
}

Write-Host "Adding files..."
git add -A

Write-Host "Committing..."
$commitOutput = & git commit -m "Initial commit" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Commit returned non-zero exit code. Message:"
    Write-Host $commitOutput
} else {
    Write-Host "Commit successful."
}

if ($RemoteUrl) {
    Write-Host "Configuring remote origin -> $RemoteUrl"
    git remote remove origin 2>$null
    git remote add origin $RemoteUrl
}

Write-Host "Setting branch to main and pushing..."
git branch -M main
git push -u origin main
