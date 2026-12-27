from awsm.agent_policy import authorize_tool

for tool, approved in [("read_file", False), ("write_patch", False),
                       ("write_patch", True), ("edit_safety_config", True),
                       ("deploy", True)]:
    print(f"{tool:18s} approved={approved!s:5s}",
          authorize_tool(tool, scope="awsm-delivery-robot", task_approved=approved))
