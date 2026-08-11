$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$backendDir = Join-Path $repoRoot "backend"
$frontendDir = Join-Path $repoRoot "frontend"
$venvPython = Join-Path $backendDir ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $venvPython)) {
  throw "Backend virtual environment not found. Run scripts\install_backend.ps1 first."
}

Set-Location $backendDir
& $venvPython -m ruff check app tests
& $venvPython -m pytest

Set-Location $frontendDir
npm.cmd run typecheck
npm.cmd run build

Write-Host "All backend and frontend checks passed."
