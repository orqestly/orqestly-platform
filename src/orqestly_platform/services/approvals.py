from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from orqestly_platform.db.models import ApprovalGate, AuditLog, Evidence
from orqestly_platform.domain.approval import APPROVAL_ACTIONS, GATE_STATUS_FROM_ACTION, GATE_TYPES


class ApprovalError(Exception):
    pass


def open_approval_gate(
    session: Session,
    run_uuid: UUID,
    gate_type: str,
    assigned_to: str,
    requested_by: str,
    timeout_seconds: int | None,
) -> ApprovalGate:
    if gate_type not in GATE_TYPES:
        raise ApprovalError("Invalid gate_type")
    if timeout_seconds is not None and timeout_seconds <= 0:
        raise ApprovalError("timeout_seconds must be a positive integer")

    timeout_at = None
    if timeout_seconds is not None:
        timeout_at = datetime.now(tz=UTC) + timedelta(seconds=timeout_seconds)

    gate = ApprovalGate(
        run_uuid=run_uuid,
        gate_type=gate_type,
        gate_status="open",
        assigned_to=assigned_to,
        requested_by=requested_by,
        timeout_seconds=timeout_seconds,
        timeout_at=timeout_at,
    )
    session.add(gate)
    session.flush()

    session.add(
        AuditLog(
            event_type="approval_opened",
            entity_type="approval_gate",
            entity_uuid=gate.gate_uuid,
            actor_identity=requested_by,
            actor_type="user",
            after_state={"gate_status": gate.gate_status, "gate_type": gate.gate_type},
            change_description="Approval gate opened",
        )
    )
    session.commit()
    session.refresh(gate)
    return gate


def resolve_approval_gate(
    session: Session,
    gate_uuid: UUID,
    action: str,
    action_by: str,
    action_reason: str,
) -> ApprovalGate:
    gate = session.scalar(select(ApprovalGate).where(ApprovalGate.gate_uuid == gate_uuid))
    if gate is None:
        raise ApprovalError("Approval gate not found")
    if action not in APPROVAL_ACTIONS:
        raise ApprovalError("Invalid action")

    previous_status = gate.gate_status
    gate.gate_status = GATE_STATUS_FROM_ACTION[action]
    gate.action = action
    gate.action_by = action_by
    gate.action_reason = action_reason
    gate.action_at = datetime.now(tz=UTC)

    session.add(
        Evidence(
            run_uuid=gate.run_uuid,
            evidence_type="approval_decision",
            evidence_name=f"approval-{gate.gate_uuid}",
            content_inline={
                "gate_type": gate.gate_type,
                "decision": action,
                "reason": action_reason,
                "action_by": action_by,
            },
            source_component="approval_engine",
        )
    )

    session.add(
        AuditLog(
            event_type="approval_resolved",
            entity_type="approval_gate",
            entity_uuid=gate.gate_uuid,
            actor_identity=action_by,
            actor_type="user",
            before_state={"gate_status": previous_status},
            after_state={"gate_status": gate.gate_status, "decision": action},
            change_description=action_reason,
        )
    )
    session.commit()
    session.refresh(gate)
    return gate
