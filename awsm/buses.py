from dataclasses import dataclass


@dataclass(frozen=True)
class BusWindow:
    frames: int
    retries: int
    bus_off: bool
    oldest_age_ms: int


def assess(window: BusWindow, *, max_retry_ratio: float = 0.02,
           max_age_ms: int = 100) -> str:
    if window.bus_off:
        return "stop_and_recover"
    if window.frames <= 0 or window.oldest_age_ms > max_age_ms:
        return "hold_for_fresh_data"
    if window.retries / window.frames > max_retry_ratio:
        return "degraded"
    return "healthy"


