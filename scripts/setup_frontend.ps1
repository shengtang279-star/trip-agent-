$workspaceRoot = Split-Path -Parent $PSScriptRoot
$frontendRoot = Join-Path $workspaceRoot 'frontend'

Set-Location $frontendRoot
npm install

Write-Host "Frontend environment setup complete."
Write-Host "Edit frontend/.env before starting the dev server."
