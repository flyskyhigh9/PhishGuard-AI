$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$backendDir = Join-Path $repoRoot "backend"
$venvPython = Join-Path $backendDir ".venv\Scripts\python.exe"

Set-Location $backendDir

if (-not (Test-Path -LiteralPath $venvPython)) {
  python -m venv .venv
}

& $venvPython -m pip install -r requirements.txt

Write-Host "Backend dependencies installed."
Write-Host "Playwright package is installed. Browser binaries may require:"
Write-Host "  cd backend"
Write-Host "  .\.venv\Scripts\python.exe -m playwright install chromium"
Write-Host "If that is blocked, the current MVP can use installed system Chrome for smoke tests."
