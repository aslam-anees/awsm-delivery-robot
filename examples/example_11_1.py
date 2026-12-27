from awsm.sim import slip_proxy, speed_limit_mps

for surface in ("clean", "dusty", "wet"):
    for payload_kg in (1.0, 7.0):
        slip = slip_proxy(surface, payload_kg)
        print(f"{surface:5s} {payload_kg:3.1f} kg  slip proxy {slip:.2f}  "
              f"speed limit {speed_limit_mps(slip):.1f} m/s")
