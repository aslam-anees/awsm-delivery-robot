from awsm.sensors import complementary_tilt

samples = [(0.10, 0.02), (0.12, 0.03), (0.08, 0.04), (0.15, 0.06), (0.11, 0.05)]
for angle in complementary_tilt(samples, alpha=0.98, dt=0.01):
    print(f"tilt={angle:.4f} rad")
