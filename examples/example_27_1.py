import math
from awsm.kinematics import forward, jacobian

l1, l2 = 0.28, 0.22
q1, q2 = math.radians(30), math.radians(60)
x, y = forward(l1, l2, q1, q2)
j = jacobian(l1, l2, q1, q2)
print(f"FK x={x:.6f} m y={y:.6f} m")
print(f"J=[[{j[0][0]:.6f}, {j[0][1]:.6f}], "
      f"[{j[1][0]:.6f}, {j[1][1]:.6f}]] m/rad")
