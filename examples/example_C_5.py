from awsm.patterns import EstimatorState, Observation, accept_observation

log = []
state = EstimatorState("awsm-03", "wrist-4", max_age_ms=100)
for obs, now in [(Observation("awsm-03", "wrist-4", 1000, 1, 0.41), 1040),
                 (Observation("awsm-03", "wrist-4", 1033, 1, 0.42), 1060),
                 (Observation("awsm-03", "wrist-5", 1066, 2, 0.43), 1080),
                 (Observation("awsm-03", "wrist-4", 1100, 3, 0.44), 1250)]:
    state = accept_observation(obs, now, state, log)
for entry in log:
    print(entry)
print("estimate:", state.value)
