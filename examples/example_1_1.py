from awsm.cadence import Frame
from awsm.clock import SimClock
from awsm.mission import control_cycle

clock = SimClock(start_ms=10_000)


def scenario(frame_age_ms, planner_timeouts):
    calls = {"plan": 0}

    def get_frame():
        return Frame(sequence=1, captured_ms=clock.now_ms() - frame_age_ms)

    def plan(frame):
        calls["plan"] += 1
        if calls["plan"] <= planner_timeouts:
            raise TimeoutError
        return {"speed_mps": 0.3, "duration_ms": 100}

    return control_cycle(get_frame, plan,
                         allows=lambda p, f: p["speed_mps"] <= 0.5,
                         execute=lambda p, expires_ms: None,
                         verify=lambda p: True, clock=clock)


print("fresh frame, planner answers:", scenario(40, 0))
print("frame is 140 ms old:         ", scenario(140, 0))
print("planner times out twice:     ", scenario(40, 2))
print("planner never answers:       ", scenario(40, 9))
