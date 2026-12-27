from awsm.cadence import InferenceCadence

cadence = InferenceCadence()
# (motion_px, phase, dropped, confidence the model would report)
stream = [(1.0, "travel", False, 0.91), (1.2, "travel", False, 0.90),
          (0.8, "travel", False, 0.90), (1.1, "travel", False, 0.88),
          (11.5, "travel", False, 0.51), (1.0, "travel", False, 0.86),
          (0.9, "travel", False, 0.88), (1.0, "travel", False, 0.88),
          (1.0, "dock", False, 0.93), (0.7, "dock", True, 0.94),
          (0.6, "dock", False, 0.94), (0.5, "dock", False, 0.95)]
runs = 0
for i, (motion, phase, dropped, confidence) in enumerate(stream):
    t_ms = round(i * 1000 / 30)
    run, reason = cadence.decide(i, t_ms, motion, phase, dropped)
    if run:
        runs += 1
        cadence.record(t_ms, confidence, phase)
    print(f"frame {i:2d} t={t_ms:3d} ms  {'INFER' if run else 'track'}  {reason}")
print(f"{runs} inferences for {len(stream)} frames")
