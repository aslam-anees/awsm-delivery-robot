from awsm.control import next_state

state = "moving"
for event in ("obstacle", "load_held", "authorized", "state_fresh"):
    state = next_state(state, event)
    print(f"{event:12s} -> {state}")
try:
    next_state("protective_stop", "authorized")
except ValueError as err:
    print("refused:", err)
