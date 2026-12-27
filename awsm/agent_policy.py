"""Chapter 21: coding agents get tools by risk, not by convenience."""

# --8<-- [start:tool_gate]
TOOL_RISK = {
    "read_file": "low",
    "search": "low",
    "run_tests": "low",
    "write_patch": "medium",     # needs an approved task
    "edit_safety_config": "high",  # never delegated to an agent
    "deploy": "high",
}


def authorize_tool(tool: str, *, scope: str, task_approved: bool) -> tuple[bool, str]:
    risk = TOOL_RISK.get(tool)
    if risk is None:
        return False, "unknown_tool"
    if scope != "awsm-delivery-robot":
        return False, "outside_repository"
    if risk == "high":
        return False, "human_only"
    if risk == "medium" and not task_approved:
        return False, "needs_approved_task"
    return True, "allowed"
# --8<-- [end:tool_gate]
