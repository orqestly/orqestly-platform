import logging

logger = logging.getLogger(__name__)


def notify_approval_opened(run_uuid: str, gate_uuid: str, assigned_to: str) -> None:
    logger.info(
        "approval_opened",
        extra={"run_uuid": run_uuid, "gate_uuid": gate_uuid, "assigned_to": assigned_to},
    )


def notify_approval_resolved(run_uuid: str, gate_uuid: str, action: str, action_by: str) -> None:
    logger.info(
        "approval_resolved",
        extra={
            "run_uuid": run_uuid,
            "gate_uuid": gate_uuid,
            "action": action,
            "action_by": action_by,
        },
    )
