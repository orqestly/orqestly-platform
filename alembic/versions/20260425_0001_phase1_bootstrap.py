"""phase1 bootstrap schema

Revision ID: 20260425_0001
Revises:
Create Date: 2026-04-25 00:00:00.000000

"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "20260425_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "runs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("run_uuid", sa.Uuid(), nullable=False, unique=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=1024), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("ingestion_source", sa.String(length=64), nullable=False),
        sa.Column("external_id", sa.String(length=256), nullable=True),
        sa.Column("external_type", sa.String(length=64), nullable=True),
        sa.Column("approval_required", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("approval_type", sa.String(length=32), nullable=True),
        sa.Column("approval_assigned_to", sa.String(length=256), nullable=True),
        sa.Column("approval_timeout_seconds", sa.Integer(), nullable=True),
        sa.Column("decision", sa.String(length=64), nullable=True),
        sa.Column("decision_reason", sa.Text(), nullable=True),
        sa.Column("test_result_summary", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("error_classification", sa.String(length=64), nullable=True),
        sa.Column("error_detail", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.CheckConstraint("status IN ('pending','in_progress','blocked','needs_review','failed','done')", name="chk_runs_status"),
    )
    op.create_index("idx_runs_status", "runs", ["status"])
    op.create_index("idx_runs_created_at", "runs", ["created_at"])

    op.create_table(
        "approval_gates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("gate_uuid", sa.Uuid(), nullable=False, unique=True),
        sa.Column("run_uuid", sa.Uuid(), sa.ForeignKey("runs.run_uuid", ondelete="CASCADE"), nullable=False),
        sa.Column("gate_type", sa.String(length=32), nullable=False),
        sa.Column("gate_sequence", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("gate_status", sa.String(length=32), nullable=False),
        sa.Column("assigned_to", sa.String(length=256), nullable=False),
        sa.Column("requested_by", sa.String(length=256), nullable=False),
        sa.Column("timeout_seconds", sa.Integer(), nullable=True),
        sa.Column("timeout_at", sa.DateTime(), nullable=True),
        sa.Column("action", sa.String(length=32), nullable=True),
        sa.Column("action_at", sa.DateTime(), nullable=True),
        sa.Column("action_by", sa.String(length=256), nullable=True),
        sa.Column("action_reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.CheckConstraint("gate_type IN ('pre_execution','ambiguity','triage','closure')", name="chk_approval_gate_type"),
        sa.CheckConstraint("gate_status IN ('pending','open','approved','rejected','escalated','timeout')", name="chk_approval_gate_status"),
    )
    op.create_index("idx_approval_gates_run_uuid", "approval_gates", ["run_uuid"])
    op.create_index("idx_approval_gates_gate_status", "approval_gates", ["gate_status"])

    op.create_table(
        "skill_execution",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("execution_uuid", sa.Uuid(), nullable=False, unique=True),
        sa.Column("run_uuid", sa.Uuid(), sa.ForeignKey("runs.run_uuid", ondelete="CASCADE"), nullable=False),
        sa.Column("skill_name", sa.String(length=256), nullable=False),
        sa.Column("skill_version", sa.String(length=32), nullable=False),
        sa.Column("execution_status", sa.String(length=32), nullable=False),
        sa.Column("input_payload", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("output_payload", sa.JSON(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(), nullable=True),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.CheckConstraint("execution_status IN ('pending','running','success','failed','timeout','skipped')", name="chk_skill_execution_status"),
    )
    op.create_index("idx_skill_execution_run_uuid", "skill_execution", ["run_uuid"])

    op.create_table(
        "evidence",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("evidence_uuid", sa.Uuid(), nullable=False, unique=True),
        sa.Column("run_uuid", sa.Uuid(), sa.ForeignKey("runs.run_uuid", ondelete="CASCADE"), nullable=False),
        sa.Column("evidence_type", sa.String(length=64), nullable=False),
        sa.Column("evidence_name", sa.String(length=512), nullable=False),
        sa.Column("content_inline", sa.JSON(), nullable=True),
        sa.Column("source_component", sa.String(length=64), nullable=True),
        sa.Column("correlation_id", sa.String(length=256), nullable=True),
        sa.Column("retention_class", sa.String(length=16), nullable=False, server_default="run"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.CheckConstraint("retention_class IN ('run','cross_run','defect','audit')", name="chk_evidence_retention_class"),
    )
    op.create_index("idx_evidence_run_uuid", "evidence", ["run_uuid"])

    op.create_table(
        "audit_log",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("audit_log_uuid", sa.Uuid(), nullable=False, unique=True),
        sa.Column("event_type", sa.String(length=64), nullable=False),
        sa.Column("entity_type", sa.String(length=64), nullable=False),
        sa.Column("entity_uuid", sa.Uuid(), nullable=True),
        sa.Column("actor_identity", sa.String(length=256), nullable=False),
        sa.Column("actor_type", sa.String(length=32), nullable=False, server_default="system"),
        sa.Column("before_state", sa.JSON(), nullable=True),
        sa.Column("after_state", sa.JSON(), nullable=True),
        sa.Column("change_description", sa.Text(), nullable=True),
        sa.Column("timestamp", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("idx_audit_log_timestamp", "audit_log", ["timestamp"])

    op.create_table(
        "configuration",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("config_key", sa.String(length=256), nullable=False, unique=True),
        sa.Column("config_value", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("config_type", sa.String(length=32), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )

    op.create_table(
        "jira_sync_state",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("sync_uuid", sa.Uuid(), nullable=False, unique=True),
        sa.Column("run_uuid", sa.Uuid(), sa.ForeignKey("runs.run_uuid", ondelete="CASCADE"), nullable=False),
        sa.Column("jira_issue_key", sa.String(length=64), nullable=False),
        sa.Column("sync_direction", sa.String(length=16), nullable=False, server_default="push"),
        sa.Column("field_mapping_state", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("conflict_detected", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("last_error_message", sa.Text(), nullable=True),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint("run_uuid", "jira_issue_key", name="uq_jira_sync_state_run_issue"),
    )

    op.execute(
        """
        INSERT INTO configuration (config_key, config_value, config_type, description)
        VALUES
            ('retention_policy.run_days', json('{"value": 30}'), 'number', 'Run evidence retention in days'),
            ('retention_policy.cross_run_days', json('{"value": 90}'), 'number', 'Cross-run memory retention in days'),
            ('retention_policy.defect_days', json('{"value": 180}'), 'number', 'Defect evidence retention in days'),
            ('approval_timeout_seconds', json('{"value": 3600}'), 'number', 'Default approval timeout in seconds'),
            ('jira_sync_batch_size', json('{"value": 50}'), 'number', 'Batch size for Jira sync operations')
        """
    )


def downgrade() -> None:
    op.drop_table("jira_sync_state")
    op.drop_table("configuration")
    op.drop_index("idx_audit_log_timestamp", table_name="audit_log")
    op.drop_table("audit_log")
    op.drop_index("idx_evidence_run_uuid", table_name="evidence")
    op.drop_table("evidence")
    op.drop_index("idx_skill_execution_run_uuid", table_name="skill_execution")
    op.drop_table("skill_execution")
    op.drop_index("idx_approval_gates_gate_status", table_name="approval_gates")
    op.drop_index("idx_approval_gates_run_uuid", table_name="approval_gates")
    op.drop_table("approval_gates")
    op.drop_index("idx_runs_created_at", table_name="runs")
    op.drop_index("idx_runs_status", table_name="runs")
    op.drop_table("runs")
