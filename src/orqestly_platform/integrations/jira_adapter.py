from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.orm import Session

from orqestly_platform.config import get_settings
from orqestly_platform.db.models import JiraSyncState


@dataclass(slots=True)
class JiraDefectPayload:
    defect_id: str
    defect_title: str
    defect_description: str
    severity: str
    status: str
    requirement_refs: list[str]
    evidence_links: list[str]
    owner: str | None = None


SEVERITY_TO_PRIORITY = {
    "critical": "Highest",
    "high": "High",
    "medium": "Medium",
    "low": "Low",
}

STATUS_TO_JIRA = {
    "pending": "To Do",
    "in_progress": "In Progress",
    "blocked": "Blocked",
    "needs_review": "In Review",
    "failed": "In Progress",
    "done": "Done",
}


def build_jira_issue_fields(payload: JiraDefectPayload) -> dict[str, object]:
    return {
        "summary": payload.defect_title,
        "description": payload.defect_description,
        "priority": {"name": SEVERITY_TO_PRIORITY.get(payload.severity, "Medium")},
        "labels": ["orqestly", payload.status],
        "status_hint": STATUS_TO_JIRA.get(payload.status, "To Do"),
        "traceability": payload.requirement_refs,
        "evidence_links": payload.evidence_links,
        "assignee": payload.owner,
    }


def sync_defect_stub(
    session: Session,
    run_uuid: UUID,
    jira_issue_key: str,
    fields: dict[str, object],
) -> JiraSyncState:
    settings = get_settings()
    state = JiraSyncState(
        run_uuid=run_uuid,
        jira_issue_key=jira_issue_key,
        sync_direction="push",
        field_mapping_state=fields,
        conflict_detected=False,
        last_error_message=None if settings.enable_jira_sync else "sync disabled by config",
    )
    session.add(state)
    session.commit()
    session.refresh(state)
    return state
