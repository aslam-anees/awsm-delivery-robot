"""Chapter 1: keep observation, inference, and verification apart."""

from dataclasses import dataclass


# --8<-- [start:evidence]
@dataclass(frozen=True)
class Evidence:
    observed: dict   # what a sensor reported, with its age
    inferred: dict   # what a model estimated from that observation
    verified: dict   # what a measurement confirmed after the robot acted


def next_step(item: Evidence, max_age_ms: int = 100,
              max_grasp_error_mm: float = 5.0) -> str:
    if item.observed["age_ms"] > max_age_ms:
        return "capture_new_frame"
    if item.inferred["grasp_error_mm"] > max_grasp_error_mm:
        return "relocalize_mug"
    if not item.verified.get("contact", False):
        return "approach_slowly"
    if item.verified.get("placement_confirmed", False):
        return "report_complete"
    return "continue_with_local_check"
# --8<-- [end:evidence]
