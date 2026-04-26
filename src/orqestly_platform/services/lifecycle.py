from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from orqestly_platform.db.models import AuditLog, Run
from orqestly_platform.domain.status import VALID_STATUSES, validate_transition


class LifecycleError(Exception):
    pass


def create_run(session: Session, title: str, description: str | None, ingestion_source: str) -> Run:
    run = Run(title=title, description=description, ingestion_source=ingestion_source, status="pending")
    session.add(run)
    session.flush()

    session.add(
        AuditLog(
            event_type="run_created",
            entity_type="run",
            entity_uuid=run.run_uuid,
            actor_identity="system",
            actor_type="system",
            after_state={"status": run.status},
            change_description="Run created",
        )
    )
    session.commit()
    session.refresh(run)
    return run


def get_run(session: Session, run_uuid: UUID) -> Run | None:
    return session.scalar(select(Run).where(Run.run_uuid == run_uuid))


def transition_run_status(
    session: Session,
    run_uuid: UUID,
    to_status: str,
    changed_by: str,
    reason: str,
) -> Run:
    run = get_run(session, run_uuid)
    if run is None:
        raise LifecycleError("Run not found")

    if to_status not in VALID_STATUSES:
        raise LifecycleError("Unknown target status")

    from_status = run.status
    if not validate_transition(from_status, to_status):
        raise LifecycleError(f"Invalid transition: {from_status} -> {to_status}")

    run.status = to_status
    session.add(
        AuditLog(
            event_type="run_status_transition",
            entity_type="run",
            entity_uuid=run.run_uuid,
            actor_identity=changed_by,
            actor_type="user",
            before_state={"status": from_status},
            after_state={"status": to_status, "reason": reason},
            change_description=reason,
        )
    )

    if to_status in {"failed", "done"}:
        run.decision = "close"
        run.decision_reason = reason

    session.commit()
    session.refresh(run)
    return run


def now_utc() -> datetime:
    return datetime.now(tz=UTC)
