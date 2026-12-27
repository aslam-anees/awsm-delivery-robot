"""Chapter 16: navigation, from a warehouse corridor outward."""

import math
from dataclasses import dataclass

# Surveyed waypoints (metres) for two corridors. A fiducial marker
# at each bay lets awsm reset its dead-reckoning uncertainty.
ROUTES = {
    "C1": [("bench", 0.0, 0.0), ("crossing", 6.0, 0.0), ("N1", 14.0, 0.0),
           ("N2", 18.0, 0.0)],
    "C2": [("bench", 0.0, 0.0), ("crossing", 6.0, 0.0), ("N3", 6.0, 12.0),
           ("N4", 6.0, 16.0)],
}


def route_to(bay: str) -> tuple[str, list[tuple[str, float, float]]]:
    for corridor, points in ROUTES.items():
        names = [name for name, _, _ in points]
        if bay in names:
            return corridor, points[: names.index(bay) + 1]
    raise KeyError(f"no surveyed route to {bay}")


# --8<-- [start:dead_reckoning]
@dataclass
class DeadReckoning:
    x: float = 0.0
    y: float = 0.0
    sigma0_m: float = 0.02          # 1-sigma uncertainty at the last fix
    noise_m2_per_m: float = 1e-4    # random wheel noise: variance grows with distance
    scale_error: float = 0.005      # wheel-radius bias grows with travel
    since_fix_m: float = 0.0

    @property
    def sigma_m(self) -> float:
        d = self.since_fix_m
        return math.sqrt(self.sigma0_m ** 2 + self.noise_m2_per_m * d
                         + (self.scale_error * d) ** 2)

    def step(self, speed_mps: float, heading_rad: float, dt_s: float) -> None:
        distance = abs(speed_mps) * dt_s
        self.x += distance * math.cos(heading_rad)
        self.y += distance * math.sin(heading_rad)
        self.since_fix_m += distance

    def fiducial_fix(self, x: float, y: float, sigma_m: float = 0.01) -> None:
        self.x, self.y = x, y
        self.sigma0_m, self.since_fix_m = sigma_m, 0.0

    def may_dock(self, tolerance_m: float, k: float = 2.0) -> bool:
        return k * self.sigma_m <= tolerance_m
# --8<-- [end:dead_reckoning]
