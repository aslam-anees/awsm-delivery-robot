"""Chapter 23: accept a task only inside the scope you tested."""

# --8<-- [start:scope]
def within_tested_scope(task: dict, tested: dict) -> tuple[bool, list[str]]:
    """tested maps each condition to the set of values covered by evaluation."""
    gaps = [f"{key}={task.get(key)!r}" for key, allowed in tested.items()
            if task.get(key) not in allowed]
    return not gaps, gaps
# --8<-- [end:scope]
