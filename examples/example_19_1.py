from awsm.safety import SafetyState, authorize_motion

request = {"speed_mps": 0.8, "task_id": "t-2"}
states = [SafetyState(True, "clear", 1.0, "t-2"),
          SafetyState(False, "warning", 0.3, "t-2"),
          SafetyState(False, "clear", 1.0, "t-9"),
          SafetyState(False, "clear", 1.0, "t-2")]
for state in states:
    print(f"{state.scanner_field:8s} stop={state.protective_stop!s:5s}",
          authorize_motion(request, state))
