$workspaceRoot = Split-Path -Parent $PSScriptRoot
$backendRoot = Join-Path $workspaceRoot 'backend'
$venvPath = Join-Path $backendRoot '.venv'

Set-Location $backendRoot

if (-not (Test-Path $venvPath)) {
    python -m venv .venv
}

$pythonExe = Join-Path $venvPath 'Scripts\python.exe'

& $pythonExe -m pip install --upgrade pip
& $pythonExe -m pip install -r requirements.txt

Write-Host "Backend environment setup complete."
Write-Host "Edit backend/.env before starting the server."
