# Orqestly Platform

Phase 1 bootstrap implementation for the Orqestly critical path.

## Scope Included

- FastAPI API service with health and orchestration endpoints
- Lifecycle/status engine with enforced transition rules
- Approval gate flow with open and resolve actions
- Celery worker runtime
- Skill runtime with baseline http_request skill
- PostgreSQL schema and Alembic migration baseline
- Jira and notification integration adapters (bootstrap level)
- GitHub Actions CI and build/deploy skeleton

## Quickstart

1. Create and activate a Python 3.12 environment.
2. Install dependencies.
3. Copy .env.example to .env and adjust values.
4. Apply migrations.
5. Start API and worker.

Commands:

python -m pip install --upgrade pip
pip install -e .[dev]
alembic upgrade head
python -m orqestly_platform.main
celery -A orqestly_platform.worker.celery_app.celery_app worker --loglevel=info

## API Endpoints

- GET /health
- POST /runs
- POST /runs/{run_uuid}/transitions
- POST /runs/{run_uuid}/approvals
- POST /approvals/{gate_uuid}/resolve
- POST /runs/{run_uuid}/skills/execute
- GET /runs/{run_uuid}

## Definition of Done Mapping

- Health endpoint works: GET /health
- Reference lifecycle path: tests/test_reference_flow.py::test_reference_run_lifecycle
- Approval open and resolve: tests/test_reference_flow.py::test_open_and_resolve_approval_gate
- Skill execution and evidence persistence: tests/test_reference_flow.py::test_http_skill_execution_stores_evidence
- Migration applies: alembic upgrade head in CI
- Basic CI checks pass: .github/workflows/ci.yml

## Notes

- This repository intentionally starts with a minimum viable schema set for Phase 1 critical path delivery.
- Additional DDL entities and deeper integration behavior can be expanded in follow-up milestones.
