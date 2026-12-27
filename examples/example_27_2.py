import math

l1, l2 = 0.28, 0.22
x, y = 0.30, 0.20
c2 = (x*x + y*y - l1*l1 - l2*l2) / (2*l1*l2)
if not -1.0 <= c2 <= 1.0:
    raise ValueError("target is outside the two-link reach")

for sign, label in ((1.0, "positive-q2"), (-1.0, "negative-q2")):
    q2 = sign * math.acos(c2)
    q1 = math.atan2(y, x) - math.atan2(
        l2 * math.sin(q2), l1 + l2 * math.cos(q2))
    print(f"{label}: q1={math.degrees(q1):.3f} deg "
          f"q2={math.degrees(q2):.3f} deg")

radius = 0.258
angle = math.radians(2.0)
linear_mm = radius * angle * 1000
chord_mm = 2 * radius * math.sin(angle / 2) * 1000
print(f"2 deg at r={radius:.3f} m: first-order={linear_mm:.3f} mm "
      f"exact={chord_mm:.3f} mm")
