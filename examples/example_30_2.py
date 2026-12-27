from awsm.coordination import Crossing, clock, find_cycle

waiting_for = {"awsm-1": "awsm-2", "awsm-2": "awsm-1"}
cycle = find_cycle(waiting_for)
priority = {"awsm-1": 0, "awsm-2": 1}
winner = min(cycle[:-1], key=priority.get)
print("wait cycle: " + " -> ".join(cycle))
print(f"tie-break: {winner} has priority")

crossing = Crossing()
print(f"{clock(0)} {winner} -> {crossing.request(winner, 0, True)}")
loser = "awsm-2" if winner == "awsm-1" else "awsm-1"
print(f"{clock(0)} {loser} -> {crossing.request(loser, 0, True)}")
crossing.enter(winner, 0)
print(f"{clock(30_000)} {loser} -> {crossing.request(loser, 30_000, False)}")
crossing.release(winner)
print(f"{clock(35_000)} {winner} -> released crossing")
print(f"{clock(35_000)} {loser} -> {crossing.request(loser, 35_000, True)}")
