from dataclasses import dataclass


@dataclass(frozen=True)
class ReflexEvent:
    fired: bool
    reason: str
    stop_output: str


def tote_drop_reflex(load_valid: bool, load_change_n: float,
                     threshold_n: float = 3.0) -> ReflexEvent:
    """Model a local protective decision; hardware enforces the real stop."""
    if not load_valid:
        return ReflexEvent(True, "load_invalid", "hold")
    if abs(load_change_n) >= threshold_n:
        return ReflexEvent(True, "unexpected_load_change", "hold")
    return ReflexEvent(False, "clear", "continue_bounded_motion")


