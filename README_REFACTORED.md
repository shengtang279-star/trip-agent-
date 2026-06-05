# Trip Agent Refactor Workspace

This directory is the production-oriented refactor workspace for the original
trip planner project.

Important rule:

- do not modify the legacy source project
- all new refactor work should happen inside this workspace

Start here:

- `STEP_BY_STEP_REFACTOR_PLAN.md`
- `docs/NEXT_REFACTOR_EXECUTION_PLAN.md`
- `docs/REFACTOR_PROGRESS.md`
- `docs/BASELINE_RUNBOOK.md`
- `docs/LOCAL_DEV_RUNBOOK.md`
- `docs/DB_MIGRATION_RUNBOOK.md`

Quick local bootstrap:

```powershell
cd F:\trip-agent(重构版)
.\scripts\copy_env_examples.ps1
.\scripts\setup_backend.ps1
.\scripts\setup_frontend.ps1
.\scripts\run_migrations.ps1
.\scripts\run_backend.ps1
```

Then in another terminal:

```powershell
cd F:\trip-agent(重构版)
.\scripts\run_frontend.ps1
```
