$workspaceRoot = Split-Path -Parent $PSScriptRoot

$backendEnvExample = Join-Path $workspaceRoot 'backend\.env.example'
$backendEnv = Join-Path $workspaceRoot 'backend\.env'
$frontendEnvExample = Join-Path $workspaceRoot 'frontend\.env.example'
$frontendEnv = Join-Path $workspaceRoot 'frontend\.env'

if ((Test-Path $backendEnvExample) -and -not (Test-Path $backendEnv)) {
    Copy-Item $backendEnvExample $backendEnv
    Write-Host "Created backend/.env from .env.example"
}

if ((Test-Path $frontendEnvExample) -and -not (Test-Path $frontendEnv)) {
    Copy-Item $frontendEnvExample $frontendEnv
    Write-Host "Created frontend/.env from .env.example"
}

Write-Host "Environment bootstrap complete."
