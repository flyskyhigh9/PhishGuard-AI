$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$backendDir = Join-Path $repoRoot "backend"
$venvPython = Join-Path $backendDir ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $venvPython)) {
  throw "Backend virtual environment not found. Run scripts\install_backend.ps1 first."
}

Set-Location $backendDir
& $venvPython -m uvicorn app.main:app --host 127.0.0.1 --port 8000
