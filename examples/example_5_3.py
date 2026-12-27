from awsm.sensors import can_approach

# docking at a bay: estimated offset, its standard deviation, and the margin
for error_m, sigma_m, margin_m in [(0.004, 0.003, 0.020), (0.010, 0.008, 0.020)]:
    ok, bound_m = can_approach(error_m, sigma_m, margin_m)
    print(f"bound {bound_m:.3f} m vs margin {margin_m:.3f} m ->",
          "approach" if ok else "observe again")
