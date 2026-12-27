from awsm.navigation import DeadReckoning, route_to

corridor, waypoints = route_to("N2")
nav = DeadReckoning()
for (name_a, xa, _), (name_b, xb, _) in zip(waypoints, waypoints[1:]):
    nav.step(speed_mps=1.0, heading_rad=0.0, dt_s=xb - xa)
    print(f"{name_a:>8s} -> {name_b:8s} x={nav.x:5.2f} m  sigma={nav.sigma_m:.3f} m")
print("may dock (5 cm):", nav.may_dock(0.05))
nav.fiducial_fix(18.0, 0.0)
print("after bay fiducial, sigma", nav.sigma_m, "may dock:", nav.may_dock(0.05))
