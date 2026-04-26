from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import JSON, Boolean, DateTime, Integer, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from orqestly_platform.db.base import Base


class Run(Base):
    __tablename__ = "runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_uuid: Mapped[UUID] = mapped_column(Uuid, unique=True, nullable=False, default=uuid4)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    title: Mapped[str] = mapped_column(String(1024), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    ingestion_source: Mapped[str] = mapped_column(String(64), nullable=False, default="api")
    external_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    external_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    approval_required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    approval_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    approval_assigned_to: Mapped[str | None] = mapped_column(String(256), nullable=True)
    approval_timeout_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    decision: Mapped[str | None] = mapped_column(String(64), nullable=True)
    decision_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    test_result_summary: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    error_classification: Mapped[str | None] = mapped_column(String(64), nullable=True)
    error_detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())


class ApprovalGate(Base):
    __tablename__ = "approval_gates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    gate_uuid: Mapped[UUID] = mapped_column(Uuid, unique=True, nullable=False, default=uuid4)
    run_uuid: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    gate_type: Mapped[str] = mapped_column(String(32), nullable=False)
    gate_sequence: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    gate_status: Mapped[str] = mapped_column(String(32), nullable=False, default="open")
    assigned_to: Mapped[str] = mapped_column(String(256), nullable=False)
    requested_by: Mapped[str] = mapped_column(String(256), nullable=False)
    timeout_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    timeout_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    action: Mapped[str | None] = mapped_column(String(32), nullable=True)
    action_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    action_by: Mapped[str | None] = mapped_column(String(256), nullable=True)
    action_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())


class SkillExecution(Base):
    __tablename__ = "skill_execution"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    execution_uuid: Mapped[UUID] = mapped_column(Uuid, unique=True, nullable=False, default=uuid4)
    run_uuid: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    skill_name: Mapped[str] = mapped_column(String(256), nullable=False)
    skill_version: Mapped[str] = mapped_column(String(32), nullable=False)
    execution_status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    input_payload: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    output_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())


class Evidence(Base):
    __tablename__ = "evidence"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    evidence_uuid: Mapped[UUID] = mapped_column(Uuid, unique=True, nullable=False, default=uuid4)
    run_uuid: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    evidence_type: Mapped[str] = mapped_column(String(64), nullable=False)
    evidence_name: Mapped[str] = mapped_column(String(512), nullable=False)
    content_inline: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    source_component: Mapped[str | None] = mapped_column(String(64), nullable=True)
    correlation_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    retention_class: Mapped[str] = mapped_column(String(16), nullable=False, default="run")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())


class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    audit_log_uuid: Mapped[UUID] = mapped_column(Uuid, unique=True, nullable=False, default=uuid4)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_uuid: Mapped[UUID | None] = mapped_column(Uuid, nullable=True)
    actor_identity: Mapped[str] = mapped_column(String(256), nullable=False)
    actor_type: Mapped[str] = mapped_column(String(32), nullable=False, default="system")
    before_state: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    after_state: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    change_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())


class Configuration(Base):
    __tablename__ = "configuration"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    config_key: Mapped[str] = mapped_column(String(256), nullable=False, unique=True)
    config_value: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    config_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())


class JiraSyncState(Base):
    __tablename__ = "jira_sync_state"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sync_uuid: Mapped[UUID] = mapped_column(Uuid, unique=True, nullable=False, default=uuid4)
    run_uuid: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    jira_issue_key: Mapped[str] = mapped_column(String(64), nullable=False)
    sync_direction: Mapped[str] = mapped_column(String(16), nullable=False, default="push")
    field_mapping_state: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    conflict_detected: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    last_error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
