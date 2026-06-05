$workspaceRoot = Split-Path -Parent $PSScriptRoot
$backendRoot = Join-Path $workspaceRoot 'backend'
$venvPython = Join-Path $backendRoot '.venv\Scripts\python.exe'

if (-not (Test-Path $venvPython)) {
    throw "Backend virtual environment not found. Run scripts/setup_backend.ps1 first."
}

Set-Location $backendRoot

# We keep the startup command explicit here so local development does not depend
# on IDE-specific launch configs or manually remembered uvicorn arguments.
& $venvPython -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
