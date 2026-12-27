"""Chapter 15: compute at the edge, in the cloud, and in between."""

from dataclasses import dataclass, field


# --8<-- [start:budget]
def check_budget(stages_ms: dict[str, float], deadline_ms: float) -> dict:
    total = sum(stages_ms.values())
    slack = deadline_ms - total
    return {"total_ms": total, "slack_ms": slack, "within_deadline": slack >= 0,
            "largest_stage": max(stages_ms, key=stages_ms.get)}
# --8<-- [end:budget]


# --8<-- [start:fresh_result]
def result_is_usable(source_frame: int, current_frame: int,
                     max_lag_frames: int = 2) -> bool:
    lag = current_frame - source_frame
    return 0 <= lag <= max_lag_frames
# --8<-- [end:fresh_result]


# --8<-- [start:release_gate]
from math import isfinite

@dataclass(frozen=True)
class CandidateReport:
    task_score: float      # held-out score measured on the target device
    p99_latency_ms: float
    peak_memory_mb: float


def release_gate(baseline: CandidateReport, candidate: CandidateReport, *,
                 max_score_loss: float, latency_budget_ms: float,
                 memory_budget_mb: float) -> list[str]:
    values = (baseline.task_score, candidate.task_score,
              candidate.p99_latency_ms, candidate.peak_memory_mb,
              max_score_loss, latency_budget_ms, memory_budget_mb)
    if not all(isfinite(x) and x >= 0 for x in values):
        return ["invalid_measurement"]
    failures = []
    if candidate.task_score < baseline.task_score - max_score_loss:
        failures.append("held_out_score")
    if candidate.p99_latency_ms > latency_budget_ms:
        failures.append("p99_latency")
    if candidate.peak_memory_mb > memory_budget_mb:
        failures.append("memory")
    return failures          # empty list: eligible for signing
# --8<-- [end:release_gate]


# --8<-- [start:receiver]
@dataclass(frozen=True)
class ActionBatch:
    robot_id: str
    sequence: int
    idempotency_key: str
    state_version: int
    expires_ms: int
    steps: tuple


@dataclass
class IdempotentReceiver:
    robot_id: str
    state_version: int = 0
    next_sequence: int = 1
    results: dict = field(default_factory=dict)

    def receive(self, batch: ActionBatch, now_ms: int, execute) -> str:
        if batch.robot_id != self.robot_id:
            return "reject:wrong_robot"
        if batch.idempotency_key in self.results:
            return self.results[batch.idempotency_key]   # retry: same answer
        if now_ms >= batch.expires_ms:
            return "reject:expired"
        if batch.sequence != self.next_sequence:
            return "reject:sequence_gap_or_replay"
        if batch.state_version != self.state_version:
            return "reject:stale_state"
        outcome = execute(batch.steps)
        self.results[batch.idempotency_key] = outcome
        self.next_sequence += 1
        return outcome
# --8<-- [end:receiver]


# --8<-- [start:breaker]
class PlannerCall:
    """Remote planner with a circuit breaker and a qualified edge fallback."""

    def __init__(self, remote, edge, events: list, max_failures: int = 3):
        self.remote, self.edge, self.events = remote, edge, events
        self.max_failures = max_failures
        self.failures = 0
        self.open = False

    def plan(self, request: dict) -> tuple[str, object]:
        if self.open:
            return "edge", self.edge(request)
        try:
            result = self.remote(request)
        except TimeoutError:
            self.failures += 1
            if self.failures >= self.max_failures:
                self.open = True
                self.events.append(("planner_circuit_open", request["task_id"]))
            return "edge", self.edge(request)
        self.failures = 0
        return "remote", result

    def probe(self, healthy: bool, task_id: str) -> None:
        if self.open and healthy:
            self.open, self.failures = False, 0
            self.events.append(("planner_circuit_closed", task_id))
# --8<-- [end:breaker]
