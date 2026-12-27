"""Chapter 5: sensors before models.

Every function here answers one question: is this measurement good enough,
fresh enough, and aligned enough to support the decision awsm is about to make?
"""

from dataclasses import dataclass


# --8<-- [start:eligible]
def eligible(signal: dict, *, max_age_ms: int = 100,
             max_occlusion: float = 0.25) -> tuple[bool, str]:
    if not signal["calibrated"]:
        return False, "recalibrate"
    if signal["age_ms"] > max_age_ms:
        return False, "refresh"
    if signal["occlusion"] >= max_occlusion:
        return False, "change_view"
    return True, "eligible"
# --8<-- [end:eligible]


# --8<-- [start:pair]
def nearest_pair(camera: list[tuple[int, str]], force: list[tuple[int, str]],
                 tolerance_ms: int) -> list[tuple[str, str, int]]:
    """Pair each camera frame with the closest force sample, if close enough."""
    pairs = []
    for t_cam, seen in camera:
        t_force, felt = min(force, key=lambda sample: abs(sample[0] - t_cam))
        delta = abs(t_force - t_cam)
        if delta <= tolerance_ms:
            pairs.append((seen, felt, delta))
    return pairs
# --8<-- [end:pair]


# --8<-- [start:approach]
def can_approach(error_m: float, sigma_m: float, margin_m: float,
                 k: float = 2.0) -> tuple[bool, float]:
    """Approach only if the error plus k standard deviations fits the margin."""
    bound_m = round(abs(error_m) + k * sigma_m, 4)
    return bound_m <= margin_m, bound_m
# --8<-- [end:approach]


# --8<-- [start:kalman]
@dataclass
class Kalman1D:
    """Constant-velocity Kalman filter: state is (position, velocity)."""
    dt: float = 0.1
    q_pos: float = 0.002     # process noise added to position each step
    q_vel: float = 0.03      # process noise added to velocity each step
    r: float = 0.04          # measurement noise variance
    x: float = 0.0
    v: float = 0.0
    p: tuple = (1.0, 0.0, 0.0, 1.0)   # covariance, row-major 2x2

    def step(self, z: float) -> tuple[float, float]:
        p00, p01, p10, p11 = self.p
        dt = self.dt
        # predict: x' = A x, P' = A P A^T + Q with A = [[1, dt], [0, 1]]
        x = self.x + dt * self.v
        v = self.v
        p00, p01, p10, p11 = (
            p00 + dt * (p10 + p01) + dt * dt * p11 + self.q_pos,
            p01 + dt * p11,
            p10 + dt * p11,
            p11 + self.q_vel,
        )
        # update with a position measurement: H = [1, 0]
        s = p00 + self.r
        k0, k1 = p00 / s, p10 / s
        innovation = z - x
        self.x, self.v = x + k0 * innovation, v + k1 * innovation
        p00, p01, p10, p11 = ((1 - k0) * p00, (1 - k0) * p01,
                              p10 - k1 * p00, p11 - k1 * p01)
        sym = (p01 + p10) / 2.0
        self.p = (p00, sym, sym, p11)
        return self.x, self.v
# --8<-- [end:kalman]


# --8<-- [start:complementary]
def complementary_tilt(samples: list[tuple[float, float]], alpha: float = 0.98,
                       dt: float = 0.01, angle_rad: float = 0.0) -> list[float]:
    """Blend gyro rate integration with accelerometer tilt."""
    angles = []
    for gyro_rad_s, accel_tilt_rad in samples:
        angle_rad = (alpha * (angle_rad + gyro_rad_s * dt)
                     + (1 - alpha) * accel_tilt_rad)
        angles.append(angle_rad)
    return angles
# --8<-- [end:complementary]
