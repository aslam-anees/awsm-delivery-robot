from awsm.evidence import Evidence, next_step

events = [
    Evidence({"age_ms": 42}, {"grasp_error_mm": 3.2}, {"contact": False}),
    Evidence({"age_ms": 141}, {"grasp_error_mm": 2.0}, {"contact": True}),
    Evidence({"age_ms": 38}, {"grasp_error_mm": 1.1},
             {"contact": True, "placement_confirmed": True}),
]
for event in events:
    print(next_step(event))
