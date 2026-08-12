$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$backendScript  = Join-Path $PSScriptRoot "start_backend.ps1"
$frontendScript = Join-Path $PSScriptRoot "start_frontend.ps1"
$demoScript     = Join-Path $PSScriptRoot "start_demo_sites.ps1"

Write-Host ""
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "  PhishGuard AI — Starting all servers" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host ""

# Launch each server in its own visible PowerShell window so logs are easy to follow.
Write-Host "[1/3] Starting Backend  (http://127.0.0.1:8000) ..." -ForegroundColor Yellow
Start-Process powershell.exe -ArgumentList "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$backendScript`"" -WindowStyle Normal

Start-Sleep -Milliseconds 500

Write-Host "[2/3] Starting Frontend (http://127.0.0.1:3000) ..." -ForegroundColor Yellow
Start-Process powershell.exe -ArgumentList "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$frontendScript`"" -WindowStyle Normal

Start-Sleep -Milliseconds 500

Write-Host "[3/3] Starting Demo Sites (http://127.0.0.1:8081) ..." -ForegroundColor Yellow
Start-Process powershell.exe -ArgumentList "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$demoScript`"" -WindowStyle Normal

Write-Host ""
Write-Host "All servers launched in separate windows." -ForegroundColor Green
Write-Host ""
Write-Host "  Backend   ->  http://127.0.0.1:8000/api/v1/health" -ForegroundColor White
Write-Host "  Frontend  ->  http://127.0.0.1:3000" -ForegroundColor White
Write-Host "  Demo Site ->  http://127.0.0.1:8081/phishing_like/hdfc_secure_verify/" -ForegroundColor White
Write-Host ""
Write-Host "Close this window or press Ctrl+C to exit the launcher." -ForegroundColor DarkGray
