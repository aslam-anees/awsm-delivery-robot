"""Planar two-link teaching geometry; angles are in radians."""
import math

# --8<-- [start:planar]
def forward(l1, l2, q1, q2):
    x = l1 * math.cos(q1) + l2 * math.cos(q1 + q2)
    y = l1 * math.sin(q1) + l2 * math.sin(q1 + q2)
    return x, y

def jacobian(l1, l2, q1, q2):
    return (
        (-l1 * math.sin(q1) - l2 * math.sin(q1 + q2),
         -l2 * math.sin(q1 + q2)),
        (l1 * math.cos(q1) + l2 * math.cos(q1 + q2),
         l2 * math.cos(q1 + q2)),
    )

# --8<-- [end:planar]


def inverse(l1: float, l2: float, x: float, y: float) -> tuple[tuple[float, float], ...]:
    """Return the two planar branches in radians; reject unreachable targets."""
    if l1 <= 0 or l2 <= 0:
        raise ValueError("link lengths must be positive")
    c2 = (x*x + y*y - l1*l1 - l2*l2) / (2*l1*l2)
    if not -1 <= c2 <= 1:
        raise ValueError("target is outside the two-link reach")
    angle = math.acos(c2)
    return tuple((math.atan2(y, x) - math.atan2(l2*math.sin(q2),
                                               l1 + l2*math.cos(q2)), q2)
                 for q2 in (angle, -angle))
