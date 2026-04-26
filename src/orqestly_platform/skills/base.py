from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class SkillMetadata:
    skill_name: str
    version: str
    input_schema: dict
    output_schema: dict
    evidence_schema: dict
    error_schema: dict


class SkillExecutionError(Exception):
    pass


class Skill:
    metadata: SkillMetadata

    def execute(self, payload: dict) -> tuple[dict, dict]:
        raise NotImplementedError
