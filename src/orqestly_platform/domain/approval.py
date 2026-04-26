GATE_TYPES = {"pre_execution", "ambiguity", "triage", "closure"}
APPROVAL_ACTIONS = {"approve", "reject", "request_changes", "defer"}


GATE_STATUS_FROM_ACTION = {
    "approve": "approved",
    "reject": "rejected",
    "request_changes": "pending",
    "defer": "pending",
}
