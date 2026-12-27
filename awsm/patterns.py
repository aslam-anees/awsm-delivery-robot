"""Appendix C: patterns that do not have a home in a single chapter.

The other Appendix C patterns live in their chapter modules:
cadence (scheduler, action chunks, latest-frame slot), ble (RSSI summary,
zone debouncer), trace (event record), autonomy (expiring permit), and
fleet (A/B slot activation).
"""

from dataclasses import dataclass
from math import hypot, isfinite


# --8<-- [start:pose_evidence]
@dataclass(frozen=True)
class PoseEvidence:
    x_m: float
    y_m: float
    frame_id: str
    observed_at_ns: int
    source_id: str
    quality: float


def accept_pose(evidence: PoseEvidence, *, now_ns: int, max_age_ns: int,
                required_frame: str, min_quality: float) -> tuple[bool, str]:
    if evidence.frame_id != required_frame:
        return False, "wrong_frame"
    if now_ns < evidence.observed_at_ns:
        return False, "clock_order_invalid"
    if now_ns - evidence.observed_at_ns > max_age_ns:
        return False, "stale"
    if not 0.0 <= evidence.quality <= 1.0:
        return False, "quality_invalid"
    if evidence.quality < min_quality:
        return False, "quality_too_low"
    return True, "evidence_accepted"
# --8<-- [end:pose_evidence]


# --8<-- [start:motion_result]
@dataclass(frozen=True)
class MotionResult:
    requested_x_m: float
    requested_y_m: float
    measured_x_m: float
    measured_y_m: float
    source_time_ns: int
    controller_status: str


def planar_tracking_error(result: MotionResult) -> dict:
    error = hypot(result.requested_x_m - result.measured_x_m,
                  result.requested_y_m - result.measured_y_m)
    return {"error_m": round(error, 4), "status": result.controller_status,
            "measured_at_ns": result.source_time_ns}
# --8<-- [end:motion_result]


# --8<-- [start:publish_gain]
@dataclass(frozen=True)
class GainLimits:
    min_gain: float
    max_gain: float
    qualified_gain: float       # the value that passed the last full release
    minimum_samples: int
    minimum_success: float


@dataclass(frozen=True)
class GainCandidate:
    value: float
    version: str
    sample_count: int
    success_rate: float


def publish_gain(candidate: GainCandidate, limits: GainLimits, accepts,
                 log: list) -> float:
    if not isfinite(candidate.value):
        log.append(("tune_rejected", "non_finite"))
        return limits.qualified_gain
    bounded = min(limits.max_gain, max(limits.min_gain, candidate.value))
    if not accepts(bounded):
        log.append(("tune_rejected", "validation"))
        return limits.qualified_gain
    if candidate.sample_count < limits.minimum_samples:
        log.append(("tune_deferred", "too_few_samples"))
        return limits.qualified_gain
    if candidate.success_rate < limits.minimum_success:
        log.append(("tune_rollback", candidate.success_rate))
        return limits.qualified_gain
    log.append(("tune_published", bounded, candidate.version))
    return bounded
# --8<-- [end:publish_gain]


# --8<-- [start:observation]
@dataclass(frozen=True)
class Observation:
    robot_id: str
    calibration_id: str
    captured_ms: int
    sequence: int
    value: float


@dataclass(frozen=True)
class EstimatorState:
    robot_id: str
    calibration_id: str
    max_age_ms: int
    last_sequence: int = 0
    value: float | None = None

    def apply(self, obs: Observation) -> "EstimatorState":
        return EstimatorState(self.robot_id, self.calibration_id,
                              self.max_age_ms, obs.sequence, obs.value)


def accept_observation(obs: Observation, now_ms: int, state: EstimatorState,
                       log: list) -> EstimatorState:
    if obs.robot_id != state.robot_id:
        log.append(("observation_rejected", "wrong_robot"))
        return state
    if obs.calibration_id != state.calibration_id:
        log.append(("observation_rejected", "calibration_changed"))
        return state
    age = now_ms - obs.captured_ms
    if age < 0 or age > state.max_age_ms:
        log.append(("observation_rejected", "expired_or_future"))
        return state
    if obs.sequence <= state.last_sequence:
        log.append(("observation_rejected", "replayed"))
        return state
    log.append(("observation_accepted", obs.sequence, age))
    return state.apply(obs)
# --8<-- [end:observation]
