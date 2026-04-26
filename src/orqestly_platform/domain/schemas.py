from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


ActorId = Annotated[
    str,
    Field(
        min_length=3,
        max_length=256,
        pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$",
    ),
]


class CreateRunRequest(BaseModel):
    title: str = Field(min_length=1, max_length=1024)
    description: str | None = None
    ingestion_source: str = "api"


class RunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    run_uuid: UUID
    status: str
    title: str
    created_at: datetime


class TransitionRequest(BaseModel):
    to_status: str
    changed_by: str
    reason: str


class OpenApprovalRequest(BaseModel):
    gate_type: Literal["pre_execution", "ambiguity", "triage", "closure"]
    assigned_to: ActorId
    requested_by: ActorId
    timeout_seconds: Annotated[int | None, Field(ge=1, le=86400)] = None


class ResolveApprovalRequest(BaseModel):
    action: Literal["approve", "reject", "request_changes", "defer"]
    action_by: ActorId
    action_reason: Annotated[str, Field(min_length=1, max_length=2000)]


class ExecuteSkillRequest(BaseModel):
    skill_name: Literal["http_request"]
    payload: dict
    actor: ActorId


class RunSummaryResponse(BaseModel):
    run_uuid: UUID
    status: str
    title: str
    approvals_open: int
    evidence_count: int
    latest_error: str | None = None
