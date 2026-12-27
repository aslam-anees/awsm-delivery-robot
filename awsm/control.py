"""Chapter 13: control, contact, and recovery."""

# --8<-- [start:recovery]
TRANSITIONS = {
    "moving":          {"obstacle": "controlled_stop", "clear": "moving"},
    "controlled_stop": {"load_held": "await_review", "fault": "protective_stop"},
    "await_review":    {"authorized": "recheck_state", "cancel": "idle"},
    "recheck_state":   {"state_fresh": "moving", "state_stale": "await_review"},
    "protective_stop": {"reset_by_person": "await_review"},
}


def next_state(state: str, event: str) -> str:
    target = TRANSITIONS.get(state, {}).get(event)
    if target is None:
        raise ValueError(f"no transition from {state!r} on {event!r}")
    return target
# --8<-- [end:recovery]


# --8<-- [start:envelope]
def check_command(speed_mps: float, duration_ms: int, *, max_speed_mps: float,
                  max_duration_ms: int) -> tuple[bool, str]:
    """Reject, do not clamp: a planner that asks for 0.7 m/s in a 0.3 m/s
    envelope has a wrong model of the world, and that is worth knowing."""
    from math import isfinite
    if not all(isfinite(v) for v in (speed_mps, duration_ms,
                                     max_speed_mps, max_duration_ms)):
        return False, "nonfinite_command_or_limit"
    if not 0 < duration_ms <= max_duration_ms:
        return False, "duration_outside_envelope"
    if abs(speed_mps) > max_speed_mps:
        return False, "speed_outside_envelope"
    return True, "accepted"
# --8<-- [end:envelope]


# --8<-- [start:advance]
REQUIRED_EVIDENCE = {
    "approach": "pose_within_tolerance",
    "pick": "load_cell_delta_ok",
    "travel": "arrived_at_bay_fiducial",
    "place": "tote_at_destination",
}


def advance(stage: str, evidence: dict) -> str:
    check = REQUIRED_EVIDENCE.get(stage)
    if check is None:
        return "review_unknown_stage"
    if not evidence.get(check, False):
        return "hold_and_collect_evidence"
    return "advance"
# --8<-- [end:advance]


# --8<-- [start:stopping]
def stopping_distance_m(speed_mps: float, reaction_s: float,
                        decel_mps2: float) -> float:
    """Reaction distance plus braking distance: v*t + v^2 / (2a)."""
    return round(speed_mps * reaction_s + speed_mps ** 2 / (2 * decel_mps2), 3)
# --8<-- [end:stopping]
