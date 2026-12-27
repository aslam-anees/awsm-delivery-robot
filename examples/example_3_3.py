from awsm.cadence import ActionChunk, accept_chunk

now_ms, version = 5_000, 17
chunks = {
    "valid":        ActionChunk("awsm-03", 17, 5_300, ((0.4, 100), (0.4, 100))),
    "late":         ActionChunk("awsm-03", 17, 4_990, ((0.4, 100),)),
    "stale state":  ActionChunk("awsm-03", 16, 5_300, ((0.4, 100),)),
    "too fast":     ActionChunk("awsm-03", 17, 5_300, ((0.4, 100), (1.6, 100))),
    "other robot":  ActionChunk("awsm-05", 17, 5_300, ((0.4, 100),)),
}
for name, chunk in chunks.items():
    verdict = accept_chunk(chunk, robot_id="awsm-03", state_version=version,
                           now_ms=now_ms, max_speed_mps=1.0, max_step_ms=150)
    print(f"{name:12s} -> {verdict}")
