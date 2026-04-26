from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.orm import Session

from orqestly_platform.db.models import Evidence, SkillExecution
from orqestly_platform.skills.base import SkillExecutionError
from orqestly_platform.skills.http_request import HttpRequestSkill


class SkillServiceError(Exception):
    pass


SKILLS = {
    "http_request": HttpRequestSkill(),
}


def execute_skill(
    session: Session,
    run_uuid: UUID,
    skill_name: str,
    payload: dict,
    actor: str,
) -> SkillExecution:
    skill = SKILLS.get(skill_name)
    if skill is None:
        raise SkillServiceError(f"Unknown skill: {skill_name}")

    started_at = datetime.now(tz=UTC)
    execution = SkillExecution(
        run_uuid=run_uuid,
        skill_name=skill.metadata.skill_name,
        skill_version=skill.metadata.version,
        execution_status="running",
        input_payload=payload,
        started_at=started_at,
    )
    session.add(execution)
    session.flush()

    try:
        output_payload, evidence_payload = skill.execute(payload)
        execution.execution_status = "success"
        execution.output_payload = output_payload
    except SkillExecutionError as exc:
        execution.execution_status = "failed"
        execution.error_message = str(exc)
        evidence_payload = {"error": str(exc)}
    finally:
        execution.completed_at = datetime.now(tz=UTC)
        execution.duration_ms = int((execution.completed_at - started_at).total_seconds() * 1000)

    session.add(
        Evidence(
            run_uuid=run_uuid,
            evidence_type="skill_execution",
            evidence_name=f"skill-{execution.execution_uuid}",
            content_inline={
                "skill_name": skill_name,
                "actor": actor,
                "execution_status": execution.execution_status,
                "output": execution.output_payload,
                "error": execution.error_message,
                "evidence": evidence_payload,
            },
            source_component="skill_runtime",
            correlation_id=str(execution.execution_uuid),
        )
    )

    session.commit()
    session.refresh(execution)
    return execution
