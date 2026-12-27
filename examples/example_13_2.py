from awsm.control import check_command, stopping_distance_m

for speed, duration in [(0.7, 80), (-0.1, 80), (0.2, 500)]:
    print(speed, duration, check_command(speed, duration, max_speed_mps=0.3,
                                         max_duration_ms=150))
print("stopping distance at 1.0 m/s:",
      stopping_distance_m(1.0, reaction_s=0.15, decel_mps2=1.5), "m")
