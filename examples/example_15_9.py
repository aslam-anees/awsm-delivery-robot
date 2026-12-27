from awsm.compute import PlannerCall

def remote(request):
    raise TimeoutError("fleet server unreachable")

edge = lambda request: f"edge-route:{request['bay']}"
events = []
planner = PlannerCall(remote, edge, events, max_failures=3)
for i in range(4):
    print(planner.plan({"task_id": f"t-{i}", "bay": "N3"}), planner.open)
planner.probe(healthy=True, task_id="t-4")
print(events)
