"""Chapter 11: simulate before contact.

`slip_proxy` is a deliberately crude stand-in for a physics engine, good for
showing how a sweep exposes sensitivity. `FloorWorld` generates a seeded shift
of delivery trips with the disturbances in the simulation, so the whole
mission loop can be exercised (and replayed) without hardware.
"""

import random
from dataclasses import dataclass

FRICTION = {"clean": 0.8, "dusty": 0.45, "wet": 0.2}


# --8<-- [start:slip]
def slip_proxy(surface: str, payload_kg: float, max_payload_kg: float = 8.0) -> float:
    """Rank slip risk from 0 to 1. This is a proxy for comparison."""
    load = min(payload_kg / max_payload_kg, 1.0)
    return round(max(0.0, min(1.0, 1.0 - FRICTION[surface] + 0.2 * load)), 2)


def speed_limit_mps(slip: float, nominal_mps: float = 1.0) -> float:
    if slip >= 0.8:
        return 0.0          # hold: the case is outside the validated envelope
    if slip >= 0.5:
        return round(nominal_mps * 0.4, 2)
    return nominal_mps
# --8<-- [end:slip]


@dataclass(frozen=True)
class Trip:
    index: int
    task_id: str
    bay: str
    tote: str
    item: str
    payload_kg: float
    label_text: str
    label_quality: str        # "clean", "smudged", or "torn"
    route: tuple[str, ...]
    surface: str
    worker_at_crossing: bool
    stale_first_frame: bool
    planner_timeouts: int
    grasp_slips: int
    placement_confirmed: bool


class FloorWorld:
    """A seeded generator of night-shift delivery trips."""

    def __init__(self, seed: int = 7):
        self.rng = random.Random(seed)

    def trip(self, index: int) -> Trip:
        r = self.rng
        bay = r.choice(["N1", "N2", "N3", "N4"])
        tote = f"{r.randrange(10_000):04d}"
        item = "white mug" if r.random() < 0.1 else "tote"
        quality = r.choices(["clean", "smudged", "torn"], [0.90, 0.08, 0.02])[0]
        label = f"BAY-{bay}-TOTE-{tote}"
        if quality == "smudged":
            label = label.replace("-", " ", 1).lower()
        elif quality == "torn":
            label = label[:6]
        route = ("C1",) if bay in ("N1", "N2") else ("C2",)
        if r.random() < 0.02:
            route = route + ("freight_elevator",)
        return Trip(
            index=index,
            task_id=f"t-{index:04d}",
            bay=bay,
            tote=tote,
            item=item,
            payload_kg=round(r.uniform(0.3, 7.5), 1),
            label_text=label,
            label_quality=quality,
            route=route,
            surface=r.choices(["clean", "dusty", "wet"], [0.85, 0.12, 0.03])[0],
            worker_at_crossing=r.random() < 0.25,
            stale_first_frame=r.random() < 0.05,
            planner_timeouts=r.choices([0, 1, 3], [0.92, 0.05, 0.03])[0],
            grasp_slips=r.choices([0, 1, 2], [0.95, 0.04, 0.01])[0],
            placement_confirmed=r.random() > 0.02,
        )
