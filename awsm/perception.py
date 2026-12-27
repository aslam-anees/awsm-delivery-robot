"""Chapter 7: see the state, not the pixel."""

from dataclasses import dataclass


# --8<-- [start:calibration]
@dataclass(frozen=True)
class Calibration:
    version: str                 # changes whenever the camera mount changes
    matrix: tuple[float, ...]    # 2-D affine: (a, b, tx, c, d, ty)


def camera_to_base(point: tuple[float, float], cal: Calibration,
                   mount_version: str) -> tuple[float, float] | None:
    if cal.version != mount_version:
        return None                          # never mix frames silently
    x, y = point
    a, b, tx, c, d, ty = cal.matrix
    return (round(a * x + b * y + tx, 4), round(c * x + d * y + ty, 4))
# --8<-- [end:calibration]


# --8<-- [start:workspace]
def within_workspace(point: tuple[float, ...],
                     bounds: list[tuple[float, float]]) -> bool:
    return all(low <= value <= high for value, (low, high) in zip(point, bounds))
# --8<-- [end:workspace]


# --8<-- [start:state_age]
def state_for_action(label: str, confidence: float, captured_ms: int,
                     now_ms: int, *, min_confidence: float = 0.8,
                     max_age_ms: int = 100) -> str:
    age_ms = now_ms - captured_ms
    if age_ms < 0:
        return "clock_error"
    if confidence < min_confidence:
        return "uncertain_label"
    if age_ms > max_age_ms:
        return "stale_geometry"
    return f"candidate:{label}"
# --8<-- [end:state_age]


# --8<-- [start:pose]
def update_pose(position: float, variance: float, measurement: float,
                sensor_variance: float, gate_m: float = 0.5):
    if sensor_variance <= 0 or variance < 0:
        return position, variance, "invalid_uncertainty"
    if abs(measurement - position) > gate_m:
        return position, variance, "request_relocalization"
    gain = variance / (variance + sensor_variance)
    estimate = position + gain * (measurement - position)
    return round(estimate, 4), round((1 - gain) * variance, 4), "updated"
# --8<-- [end:pose]
