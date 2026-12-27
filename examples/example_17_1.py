from awsm.trace import TraceLog, correlate

log = TraceLog()
log.write("t-8", "awsm-03", 100, "camera", "1.0.0", "frame", {"seq": 41})
log.write("t-7", "awsm-05", 110, "safety", "1.0.0", "protective_stop", {})
log.write("t-8", "awsm-03", 125, "planner", "1.0.0", "plan", {"source": "edge"})
log.write("t-8", "awsm-03", 125, "control", "1.0.0", "command", {"mps": 0.4})
for event in correlate(log.events, "t-8"):
    print(event.to_json())
