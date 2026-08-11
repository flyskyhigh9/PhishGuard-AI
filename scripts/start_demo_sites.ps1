$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$demoDir = Join-Path $repoRoot "demo_sites"

python -m http.server 8081 --bind 127.0.0.1 --directory $demoDir
