$workspaceRoot = Split-Path -Parent $PSScriptRoot
$backendRoot = Join-Path $workspaceRoot 'backend'
$venvPython = Join-Path $backendRoot '.venv\Scripts\python.exe'

if (Test-Path $venvPython) {
    $pythonExe = $venvPython
} else {
    $pythonExe = 'python'
}

Set-Location $workspaceRoot

# Keep tests independent from local secrets and database availability.
$env:DB_PASSWORD = if ($env:DB_PASSWORD) { $env:DB_PASSWORD } else { 'test-password' }
$env:SECRET_KEY = if ($env:SECRET_KEY) { $env:SECRET_KEY } else { 'test-secret-key' }
$env:API_KEY = if ($env:API_KEY) { $env:API_KEY } else { 'test-api-key' }
$env:AMAP_API_KEY = if ($env:AMAP_API_KEY) { $env:AMAP_API_KEY } else { 'test-amap-key' }
$env:AUTO_CREATE_TABLES = 'false'

& $pythonExe -m pytest tests\backend
exit $LASTEXITCODE
