from collections.abc import Mapping

Status = str

VALID_STATUSES = {
    "pending",
    "in_progress",
    "blocked",
    "needs_review",
    "failed",
    "done",
}

TRANSITIONS: Mapping[Status, set[Status]] = {
    "pending": {"in_progress", "blocked"},
    "in_progress": {"needs_review", "failed", "done"},
    "needs_review": {"in_progress", "failed", "done"},
    "blocked": {"pending", "in_progress"},
    "failed": {"in_progress"},
    "done": set(),
}


def validate_transition(from_status: Status, to_status: Status) -> bool:
    if from_status not in VALID_STATUSES or to_status not in VALID_STATUSES:
        return False
    return to_status in TRANSITIONS[from_status]
