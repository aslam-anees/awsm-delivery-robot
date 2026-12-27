from collections.abc import Sequence


from awsm.coordination import hungarian


robots = ["robot-1", "robot-2", "robot-3"]
tasks = ["task-A", "task-B", "task-C"]
costs = [[9, 2, 7], [6, 4, 3], [5, 8, 1]]
assignment, total = hungarian(costs)
for i, j in enumerate(assignment):
    print(f"{robots[i]} -> {tasks[j]} (cost {costs[i][j]})")
print(f"total cost: {total}")
