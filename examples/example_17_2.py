from awsm.mission import Shift, deliver, make_planner
from awsm.sim import FloorWorld
from awsm.trace import replay

shift = Shift(planner=make_planner([]))
world = FloorWorld(seed=7)
results = [deliver(world.trip(i), shift) for i in range(200)]
stale = [r.task_id for r in results
         if any(e.task_id == r.task_id and e.payload.get("decision") == "refresh"
                for e in shift.trace.events)]
print(len(stale), "trips refreshed a stale frame; replaying", stale[0])
for recorded, again, same in replay(shift.trace.events, stale[0]):
    print(f"recorded={recorded:8s} replayed={again:8s} same={same}")
