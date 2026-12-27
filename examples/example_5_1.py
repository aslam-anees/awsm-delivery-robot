from awsm.sensors import eligible

signals = [
    {"name": "front_rgb", "age_ms": 42, "calibrated": True, "occlusion": 0.10},
    {"name": "front_depth", "age_ms": 140, "calibrated": True, "occlusion": 0.0},
    {"name": "wrist_cam", "age_ms": 30, "calibrated": True, "occlusion": 0.40},
    {"name": "spare_cam", "age_ms": 20, "calibrated": False, "occlusion": 0.0},
]
for signal in signals:
    ok, decision = eligible(signal)
    print(f"{signal['name']:12s} {decision}")
