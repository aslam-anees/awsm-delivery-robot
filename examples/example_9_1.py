from awsm.episodes import validate_episode

good = {"task": "place tote", "operator": "op-3", "robot": "awsm-03",
        "start_ms": 1200, "end_ms": 4550, "outcome": "placed",
        "calibration": "wrist-4"}
bad = {"task": "place tote", "robot": "awsm-03", "start_ms": 4550,
       "end_ms": 1200, "outcome": "probably fine"}
print("good:", validate_episode(good) or "valid")
print("bad: ", validate_episode(bad))
