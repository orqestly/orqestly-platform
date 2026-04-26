import socket
from urllib.parse import urlparse
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from orqestly_platform.config import get_settings
from orqestly_platform.db.models import ApprovalGate, Evidence, Run
from orqestly_platform.db.session import get_session
from orqestly_platform.domain.schemas import (
    CreateRunRequest,
    ExecuteSkillRequest,
    OpenApprovalRequest,
    ResolveApprovalRequest,
    RunResponse,
    RunSummaryResponse,
    TransitionRequest,
)
from orqestly_platform.integrations.notifications import (
    notify_approval_opened,
    notify_approval_resolved,
)
from orqestly_platform.services.approvals import ApprovalError, open_approval_gate, resolve_approval_gate
from orqestly_platform.services.lifecycle import LifecycleError, create_run, get_run, transition_run_status
from orqestly_platform.services.skills import SkillServiceError, execute_skill

router = APIRouter()


@router.get("/health")
def health(db: Session = Depends(get_session)) -> dict:
    db_ok = True
    redis_ok = True

    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    settings = get_settings()
    try:
        parsed = urlparse(settings.redis_url)
        host = parsed.hostname or "localhost"
        port = parsed.port or 6379
        with socket.create_connection((host, port), timeout=2):
            redis_ok = True
    except Exception:
        redis_ok = False

    status = "ok" if db_ok else "degraded"
    return {"status": status, "checks": {"database": db_ok, "redis": redis_ok}}


@router.post("/runs", response_model=RunResponse)
def create_run_endpoint(payload: CreateRunRequest, db: Session = Depends(get_session)) -> Run:
    run = create_run(db, payload.title, payload.description, payload.ingestion_source)
    return run


@router.post("/runs/{run_uuid}/transitions", response_model=RunResponse)
def transition_run_endpoint(
    run_uuid: UUID,
    payload: TransitionRequest,
    db: Session = Depends(get_session),
) -> Run:
    try:
        run = transition_run_status(db, run_uuid, payload.to_status, payload.changed_by, payload.reason)
    except LifecycleError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return run


@router.post("/runs/{run_uuid}/approvals")
def open_approval_endpoint(
    run_uuid: UUID,
    payload: OpenApprovalRequest,
    db: Session = Depends(get_session),
) -> dict:
    try:
        gate = open_approval_gate(
            db,
            run_uuid,
            payload.gate_type,
            payload.assigned_to,
            payload.requested_by,
            payload.timeout_seconds,
        )
    except ApprovalError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    notify_approval_opened(str(run_uuid), str(gate.gate_uuid), payload.assigned_to)
    return {
        "gate_uuid": str(gate.gate_uuid),
        "gate_type": gate.gate_type,
        "gate_status": gate.gate_status,
    }


@router.post("/approvals/{gate_uuid}/resolve")
def resolve_approval_endpoint(
    gate_uuid: UUID,
    payload: ResolveApprovalRequest,
    db: Session = Depends(get_session),
) -> dict:
    try:
        gate = resolve_approval_gate(db, gate_uuid, payload.action, payload.action_by, payload.action_reason)
    except ApprovalError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    notify_approval_resolved(str(gate.run_uuid), str(gate.gate_uuid), payload.action, payload.action_by)
    return {
        "gate_uuid": str(gate.gate_uuid),
        "gate_status": gate.gate_status,
        "action": gate.action,
    }


@router.post("/runs/{run_uuid}/skills/execute")
def execute_skill_endpoint(
    run_uuid: UUID,
    payload: ExecuteSkillRequest,
    db: Session = Depends(get_session),
) -> dict:
    if payload.skill_name != "http_request":
        raise HTTPException(status_code=400, detail="Only http_request is supported in phase 1 bootstrap")

    try:
        execution = execute_skill(db, run_uuid, payload.skill_name, payload.payload, payload.actor)
    except SkillServiceError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "execution_uuid": str(execution.execution_uuid),
        "execution_status": execution.execution_status,
        "error_message": execution.error_message,
    }


@router.get("/runs/{run_uuid}", response_model=RunSummaryResponse)
def get_run_summary(run_uuid: UUID, db: Session = Depends(get_session)) -> RunSummaryResponse:
    run = get_run(db, run_uuid)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")

    approvals_open = db.scalar(
        select(func.count(ApprovalGate.id)).where(
            ApprovalGate.run_uuid == run_uuid,
            ApprovalGate.gate_status == "open",
        )
    )
    evidence_count = db.scalar(select(func.count(Evidence.id)).where(Evidence.run_uuid == run_uuid))

    return RunSummaryResponse(
        run_uuid=run.run_uuid,
        status=run.status,
        title=run.title,
        approvals_open=approvals_open or 0,
        evidence_count=evidence_count or 0,
        latest_error=run.error_detail,
    )
