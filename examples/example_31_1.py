limit_ms = 150
paths = {
    "planner path": [100, 80, 250, 30, 20],
    "local reflex": [4, 3, 2],
}
for name, stages in paths.items():
    total_ms = sum(stages)
    status = "within limit" if total_ms <= limit_ms else "over limit"
    print(f"{name}: {total_ms} ms, {status}")
