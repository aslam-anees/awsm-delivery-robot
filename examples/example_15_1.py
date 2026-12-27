from awsm.compute import check_budget

stages_ms = {"capture": 12, "queue": 8, "inference": 35, "planning": 10,
             "controller": 15, "actuation": 20}
print(check_budget(stages_ms, deadline_ms=120))
