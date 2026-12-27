from awsm.compute import ActionBatch, IdempotentReceiver

robot = IdempotentReceiver("awsm-03", state_version=17)
execute = lambda steps: f"executed {len(steps)} steps"
batch = ActionBatch("awsm-03", 1, "plan-88/1", 17, 5_300, ((0.4, 100),) * 3)
print(robot.receive(batch, 5_000, execute))
print(robot.receive(batch, 5_050, execute))                  # network retry
late = ActionBatch("awsm-03", 2, "plan-88/2", 17, 5_100, ((0.4, 100),))
print(robot.receive(late, 5_200, execute))
skip = ActionBatch("awsm-03", 3, "plan-88/3", 17, 6_000, ((0.4, 100),))
print(robot.receive(skip, 5_200, execute))
