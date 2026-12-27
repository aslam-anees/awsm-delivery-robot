"""Chapter 17: human-level debugging needs provenance, correlation, and replay."""

import json
from dataclasses import asdict, dataclass, field


# --8<-- [start:event]
@dataclass(frozen=True)
class Event:
    task_id: str          # correlates robot, edge, and fleet-server records
    robot_id: str
    t_ms: int             # robot monotonic time, not wall-clock time
    component: str
    version: str
    kind: str
    payload: dict = field(default_factory=dict)

    def to_json(self) -> str:
        return json.dumps(asdict(self), separators=(",", ":"), sort_keys=True)
# --8<-- [end:event]


class TraceLog:
    def __init__(self) -> None:
        self.events: list[Event] = []

    def write(self, *args, **kwargs) -> Event:
        event = Event(*args, **kwargs)
        self.events.append(event)
        return event

    def dump(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as fh:
            for event in self.events:
                fh.write(event.to_json() + "\n")

    @staticmethod
    def load(path: str) -> list[Event]:
        with open(path, encoding="utf-8") as fh:
            return [Event(**json.loads(line)) for line in fh if line.strip()]


# --8<-- [start:correlate]
def correlate(events: list[Event], task_id: str) -> list[Event]:
    # sorted() is stable: events with equal timestamps keep their write order
    return sorted((e for e in events if e.task_id == task_id),
                  key=lambda e: e.t_ms)
# --8<-- [end:correlate]


# --8<-- [start:replay]
def motion_decision(record: dict) -> str:
    """Pure function of a recorded input: the same record gives the same answer."""
    if record["age_ms"] > record["max_age_ms"]:
        return "refresh"
    if record["confidence"] < record["min_confidence"]:
        return "defer"
    return "continue"


def replay(events: list[Event], task_id: str) -> list[tuple[str, str, bool]]:
    checks = []
    for e in correlate(events, task_id):
        if e.kind == "motion_decision":
            again = motion_decision(e.payload["inputs"])
            checks.append((e.payload["decision"], again,
                           again == e.payload["decision"]))
    return checks
# --8<-- [end:replay]
