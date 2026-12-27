"""Chapter 19: the stop path does not ask the planner for permission."""

from dataclasses import dataclass


# --8<-- [start:safety]
@dataclass(frozen=True)
class SafetyState:
    """Owned by the safety controller, fed by the scanner, bumper, and e-stop.
    Nothing in the planner or the fleet server can write to it."""
    protective_stop: bool
    scanner_field: str        # "clear", "warning", or "protective"
    max_speed_mps: float      # set by the active scanner field
    active_task: str | None


def authorize_motion(request: dict, safety: SafetyState) -> tuple[bool, str]:
    if safety.protective_stop or safety.scanner_field == "protective":
        return False, "protective_stop_active"
    if request["speed_mps"] > safety.max_speed_mps:
        return False, "speed_above_field_limit"
    if request["task_id"] != safety.active_task:
        return False, "task_scope_mismatch"
    return True, "accepted_for_controller_review"
# --8<-- [end:safety]
