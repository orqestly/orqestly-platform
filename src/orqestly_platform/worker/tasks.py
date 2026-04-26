from uuid import UUID

from orqestly_platform.db.session import SessionLocal
from orqestly_platform.services.skills import execute_skill
from orqestly_platform.worker.celery_app import celery_app


@celery_app.task(name="orqestly.execute_http_request")
def execute_http_request_task(run_uuid: str, payload: dict) -> dict:
    session = SessionLocal()
    try:
        execution = execute_skill(session, UUID(run_uuid), "http_request", payload, "worker@orqestly.io")
        return {
            "execution_uuid": str(execution.execution_uuid),
            "status": execution.execution_status,
        }
    finally:
        session.close()
