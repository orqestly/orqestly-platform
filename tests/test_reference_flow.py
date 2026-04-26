from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from orqestly_platform.db.models import ApprovalGate, Evidence
from orqestly_platform.services.skills import SKILLS


def test_reference_run_lifecycle(client):
    created = client.post(
        "/runs",
        json={"title": "Reference Run", "description": "phase1 reference", "ingestion_source": "api"},
    )
    assert created.status_code == 200

    run_uuid = created.json()["run_uuid"]

    for to_status in ["in_progress", "needs_review", "in_progress", "done"]:
        transitioned = client.post(
            f"/runs/{run_uuid}/transitions",
            json={"to_status": to_status, "changed_by": "qa.lead@orqestly.io", "reason": "progress"},
        )
        assert transitioned.status_code == 200
        assert transitioned.json()["status"] == to_status


def test_open_and_resolve_approval_gate(client, session: Session):
    created = client.post(
        "/runs",
        json={"title": "Approval Run", "description": None, "ingestion_source": "api"},
    )
    run_uuid = created.json()["run_uuid"]

    opened = client.post(
        f"/runs/{run_uuid}/approvals",
        json={
            "gate_type": "pre_execution",
            "assigned_to": "po@orqestly.io",
            "requested_by": "orchestrator@orqestly.io",
            "timeout_seconds": 120,
        },
    )
    assert opened.status_code == 200
    gate_uuid = opened.json()["gate_uuid"]

    resolved = client.post(
        f"/approvals/{gate_uuid}/resolve",
        json={"action": "approve", "action_by": "po@orqestly.io", "action_reason": "ready"},
    )
    assert resolved.status_code == 200
    assert resolved.json()["gate_status"] == "approved"

    gate = session.scalar(select(ApprovalGate).where(ApprovalGate.gate_uuid == UUID(gate_uuid)))
    assert gate is not None
    assert gate.action == "approve"


def test_http_skill_execution_stores_evidence(client, session: Session, monkeypatch):
    def fake_execute(payload: dict) -> tuple[dict, dict]:
        output = {
            "actual_status": 200,
            "response_headers": {"content-type": "application/json"},
            "response_body": {"ok": True, "message": "pong"},
            "assertion_results": [{"name": "expected_status", "passed": True}],
            "duration_ms": 5,
            "outcome_status": "passed",
        }
        evidence = {
            "request": payload,
            "response": output,
            "assertions": output["assertion_results"],
        }
        return output, evidence

    monkeypatch.setattr(SKILLS["http_request"], "execute", fake_execute)

    created = client.post(
        "/runs",
        json={"title": "Skill Run", "description": None, "ingestion_source": "api"},
    )
    run_uuid = created.json()["run_uuid"]

    executed = client.post(
        f"/runs/{run_uuid}/skills/execute",
        json={
            "skill_name": "http_request",
            "actor": "worker@orqestly.io",
            "payload": {
                "method": "GET",
                "url": "https://example.test/ping",
                "expected_status": 200,
                "expected_assertions": [{"path": "ok", "equals": True}],
                "timeout_ms": 1000,
            },
        },
    )

    assert executed.status_code == 200
    assert executed.json()["execution_status"] == "success"

    count = session.scalar(select(func.count(Evidence.id)).where(Evidence.run_uuid == UUID(run_uuid)))
    assert count is not None
    assert count >= 1
