from awsm.perception import state_for_action

print(state_for_action("tote", 0.94, captured_ms=1000, now_ms=1080))
print(state_for_action("tote", 0.94, captured_ms=1000, now_ms=1250))
print(state_for_action("tote", 0.62, captured_ms=1350, now_ms=1400))
