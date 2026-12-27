"""Chapter 3: the 3:1:3 pattern.

Run the expensive model on a schedule (every third frame by default), run it
sooner when the evidence says the scene changed, and never let a slow model
work through a backlog of frames that no longer describe the world.
"""

from dataclasses import dataclass
from threading import Lock


# --8<-- [start:cadence]
@dataclass
class InferenceCadence:
    stride: int = 3                 # full inference on every Nth frame
    motion_threshold_px: float = 8.0
    confidence_floor: float = 0.55
    max_state_age_ms: int = 100     # three frames at 30 fps
    last_infer_ms: int | None = None
    last_confidence: float | None = None
    last_phase: str | None = None

    def decide(self, frame_index: int, t_ms: int, motion_px: float,
               phase: str, dropped: bool = False) -> tuple[bool, str]:
        if dropped:
            return False, "dropped_frame"
        if self.last_infer_ms is None:
            return True, "first_frame"
        if motion_px >= self.motion_threshold_px:
            return True, "scene_changed"
        if phase != self.last_phase:
            return True, "phase_changed"
        if (self.last_confidence is not None
                and self.last_confidence < self.confidence_floor):
            return True, "low_confidence"
        if frame_index % self.stride == 0:
            return True, "cadence"
        if t_ms - self.last_infer_ms >= self.max_state_age_ms:
            return True, "state_too_old"    # e.g. the cadence frame was dropped
        return False, "track"

    def record(self, t_ms: int, confidence: float, phase: str) -> None:
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("confidence must be between zero and one")
        self.last_infer_ms = t_ms
        self.last_confidence = confidence
        self.last_phase = phase
# --8<-- [end:cadence]


# --8<-- [start:chunk]
@dataclass(frozen=True)
class ActionChunk:
    robot_id: str
    state_version: int
    expires_ms: int
    steps: tuple[tuple[float, int], ...]   # (speed_mps, duration_ms)


def accept_chunk(chunk: ActionChunk, *, robot_id: str, state_version: int,
                 now_ms: int, max_speed_mps: float, max_step_ms: int) -> str:
    if chunk.robot_id != robot_id:
        return "reject_wrong_robot"
    if now_ms >= chunk.expires_ms:
        return "discard_expired"
    if chunk.state_version != state_version:
        return "request_replan"
    for speed_mps, duration_ms in chunk.steps:
        if abs(speed_mps) > max_speed_mps or not 0 < duration_ms <= max_step_ms:
            return "stop_and_report"
    return "execute_with_checks"
# --8<-- [end:chunk]


# --8<-- [start:slot]
@dataclass(frozen=True)
class Frame:
    sequence: int
    captured_ms: int
    payload: object = None


class LatestFrameSlot:
    """Holds at most one pending frame; a newer frame replaces an older one."""

    def __init__(self) -> None:
        self._lock = Lock()
        self._frame: Frame | None = None
        self.replaced = 0

    def publish(self, frame: Frame) -> None:
        with self._lock:
            if self._frame is None or frame.sequence > self._frame.sequence:
                if self._frame is not None:
                    self.replaced += 1
                self._frame = frame

    def take_after(self, last_sequence: int, now_ms: int,
                   max_age_ms: int) -> tuple[Frame | None, str]:
        with self._lock:
            frame = self._frame
        if frame is None:
            return None, "no_frame"
        if frame.sequence <= last_sequence:
            return None, "already_seen"
        if now_ms - frame.captured_ms > max_age_ms:
            return None, "stale"
        return frame, "ready"
# --8<-- [end:slot]
