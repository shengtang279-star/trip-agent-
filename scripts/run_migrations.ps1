$Action = if ($args.Count -gt 0) { $args[0] } else { "upgrade" }
$Revision = if ($args.Count -gt 1) { $args[1] } else { "head" }

$workspaceRoot = Split-Path -Parent $PSScriptRoot
$backendRoot = Join-Path $workspaceRoot 'backend'
$venvPython = Join-Path $backendRoot '.venv\Scripts\python.exe'

if (-not (Test-Path $venvPython)) {
    throw "Backend virtual environment not found. Run scripts/setup_backend.ps1 first."
}

Set-Location $backendRoot

function Assert-DatabaseEnvironment {
    $requiredNames = @("DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME")
    $missingNames = @()

    foreach ($name in $requiredNames) {
        if ([string]::IsNullOrWhiteSpace([Environment]::GetEnvironmentVariable($name))) {
            $missingNames += $name
        }
    }

    if ($missingNames.Count -gt 0) {
        throw "Missing database environment variables for Alembic: $($missingNames -join ', '). Load backend/.env.production.example values or the server secret environment first."
    }
}

# Running Alembic through the backend virtual environment keeps migration
# behavior consistent with the installed project dependencies.
switch ($Action) {
    "upgrade" {
        Assert-DatabaseEnvironment
        & $venvPython -m alembic upgrade $Revision
        break
    }
    "downgrade" {
        Assert-DatabaseEnvironment
        & $venvPython -m alembic downgrade $Revision
        break
    }
    "current" {
        Assert-DatabaseEnvironment
        & $venvPython -m alembic current
        break
    }
    "history" {
        & $venvPython -m alembic history
        break
    }
    "check" {
        Assert-DatabaseEnvironment
        & $venvPython -m alembic current
        if ($LASTEXITCODE -ne 0) {
            exit $LASTEXITCODE
        }
        & $venvPython -m alembic heads
        break
    }
    default {
        throw "Unsupported migration action '$Action'. Use upgrade, downgrade, current, history, or check."
    }
}
