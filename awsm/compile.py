"""Chapter 12: let models discover, then compile what they found into rules."""

import math
from dataclasses import dataclass, field


# --8<-- [start:boundary]
def sweep_boundary(rows: list[tuple[float, bool]],
                   candidates: tuple[float, ...]
                   ) -> list[tuple[float, float, int, int]]:
    """For each threshold: accuracy, false accepts, false rejects."""
    results = []
    for t in candidates:
        false_accept = sum(1 for v, ok in rows if v >= t and not ok)
        false_reject = sum(1 for v, ok in rows if v < t and ok)
        accuracy = 1 - (false_accept + false_reject) / len(rows)
        results.append((t, round(accuracy, 3), false_accept, false_reject))
    return results
# --8<-- [end:boundary]


# --8<-- [start:disagree]
def disagreements(model, rule, rows: list[float]) -> list[tuple[float, bool, bool]]:
    return [(x, model(x), rule(x)) for x in rows if model(x) != rule(x)]
# --8<-- [end:disagree]


# --8<-- [start:tuner]
ARMS = (1, 2, 3, 4)      # qualified strides: infer on every Nth frame
SAFE_ARM = 1
MIN_SUCCESS = 0.95


@dataclass
class MeanBandit:
    """Greedy over observed mean reward; a stand-in for a contextual bandit."""
    totals: dict = field(default_factory=lambda: {a: 0.0 for a in ARMS})
    counts: dict = field(default_factory=lambda: {a: 0 for a in ARMS})
    frozen: bool = False

    def choose(self) -> int:
        untried = [a for a in ARMS if self.counts[a] == 0]
        if untried:
            return untried[0]
        return max(ARMS, key=lambda a: self.totals[a] / self.counts[a])

    def update(self, arm: int, reward: float) -> None:
        if not self.frozen:
            self.totals[arm] += reward
            self.counts[arm] += 1


class CadenceTuner:
    def __init__(self, bandit: MeanBandit, allowed, log: list):
        self.bandit, self.allowed, self.log = bandit, allowed, log
        self.enabled, self.current = True, SAFE_ARM

    def choose(self, sensors_fresh: bool) -> int:
        if not self.enabled:
            return SAFE_ARM              # stays here until a human re-enables tuning
        if not sensors_fresh:
            return self.rollback("stale_sensor_state")
        arm = self.bandit.choose()
        if arm not in ARMS or not self.allowed(arm):
            return self.rollback("validator_rejected_cadence")
        self.current = arm
        self.log.append(("cadence_selected", arm))
        return arm

    def observe(self, arm: int, success_rate: float, cost: float) -> int:
        reward = success_rate - cost
        if not math.isfinite(reward) or success_rate < MIN_SUCCESS:
            return self.rollback("success_gate_failed")
        self.bandit.update(arm, max(-1.0, min(1.0, reward)))
        return self.current

    def rollback(self, reason: str) -> int:
        self.enabled, self.current = False, SAFE_ARM
        self.bandit.frozen = True
        self.log.append(("rollback", reason))
        return SAFE_ARM
# --8<-- [end:tuner]
