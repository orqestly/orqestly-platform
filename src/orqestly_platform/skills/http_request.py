from __future__ import annotations

from time import perf_counter

import httpx

from orqestly_platform.skills.base import Skill, SkillExecutionError, SkillMetadata


class HttpRequestSkill(Skill):
    metadata = SkillMetadata(
        skill_name="http_request",
        version="1.0.0",
        input_schema={
            "method": "string",
            "url": "string",
            "headers": "object",
            "query": "object",
            "body": "object|string|null",
            "expected_status": "integer",
            "expected_assertions": "array",
            "timeout_ms": "integer",
        },
        output_schema={
            "actual_status": "integer",
            "response_headers": "object",
            "response_body": "object|string|null",
            "assertion_results": "array",
            "duration_ms": "integer",
            "outcome_status": "string",
        },
        evidence_schema={"request": "object", "response": "object", "assertions": "array"},
        error_schema={"error_class": "string", "error_message": "string"},
    )

    def execute(self, payload: dict) -> tuple[dict, dict]:
        method = payload.get("method", "GET")
        url = payload.get("url")
        if not url:
            raise SkillExecutionError("url is required")

        timeout_ms = int(payload.get("timeout_ms", 5000))
        expected_status = payload.get("expected_status")
        expected_assertions = payload.get("expected_assertions", [])

        start = perf_counter()
        try:
            with httpx.Client(timeout=timeout_ms / 1000) as client:
                response = client.request(
                    method=method,
                    url=url,
                    headers=payload.get("headers"),
                    params=payload.get("query"),
                    json=payload.get("body"),
                )
        except httpx.TimeoutException as exc:
            raise SkillExecutionError(f"timeout: {exc}") from exc
        except httpx.HTTPError as exc:
            raise SkillExecutionError(f"network_failure: {exc}") from exc

        duration_ms = int((perf_counter() - start) * 1000)
        response_body: dict | str | None
        try:
            response_body = response.json()
        except ValueError:
            response_body = response.text

        assertion_results: list[dict] = []
        if expected_status is not None:
            assertion_results.append(
                {
                    "name": "expected_status",
                    "passed": response.status_code == expected_status,
                    "expected": expected_status,
                    "actual": response.status_code,
                }
            )

        for assertion in expected_assertions:
            assertion_results.append(_evaluate_assertion(assertion, response_body))

        outcome_status = "passed" if all(item["passed"] for item in assertion_results) else "failed"

        output = {
            "actual_status": response.status_code,
            "response_headers": dict(response.headers),
            "response_body": response_body,
            "assertion_results": assertion_results,
            "duration_ms": duration_ms,
            "outcome_status": outcome_status,
        }
        evidence = {
            "request": {
                "method": method,
                "url": url,
                "headers": payload.get("headers"),
                "query": payload.get("query"),
                "body": payload.get("body"),
            },
            "response": {
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "body": response_body,
            },
            "assertions": assertion_results,
        }
        return output, evidence


def _evaluate_assertion(assertion: dict, response_body: dict | str | None) -> dict:
    path = assertion.get("path", "")
    expected = assertion.get("equals")

    actual = None
    if isinstance(response_body, dict) and path:
        actual = _resolve_path(response_body, path)

    passed = actual == expected
    return {
        "name": f"assert:{path}",
        "passed": passed,
        "expected": expected,
        "actual": actual,
    }


def _resolve_path(value: dict, path: str) -> object | None:
    current = value
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current
