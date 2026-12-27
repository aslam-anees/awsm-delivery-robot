"""Chapter 20: maintain the fleet with evidence, not hope."""

from dataclasses import dataclass, field


# --8<-- [start:canary]
def rollout_decision(robot_hours: float, critical_events: int,
                     assist_rate: float, baseline_assist_rate: float,
                     min_robot_hours: float = 40.0) -> str:
    if critical_events > 0:
        return "rollback_and_investigate"
    if robot_hours < min_robot_hours:
        return "hold_canary"
    if assist_rate > 1.5 * baseline_assist_rate:
        return "hold_and_review_assists"
    return "propose_next_cohort"      # a person approves the expansion
# --8<-- [end:canary]


# --8<-- [start:ab_slots]
@dataclass
class Device:
    slots: dict = field(default_factory=lambda: {"A": "rel-41", "B": None})
    active: str = "A"
    log: list = field(default_factory=list)

    def activate(self, digest: str, signature_ok: bool, boots: bool,
                 task_probe_ok: bool) -> str:
        inactive = "B" if self.active == "A" else "A"
        if not signature_ok:
            return self._rollback("signature", digest)
        self.slots[inactive] = digest
        if not boots:
            return self._rollback("boot", digest)
        if not task_probe_ok:
            return self._rollback("task_probe", digest)
        previous, self.active = self.slots[self.active], inactive
        self.log.append(("release_active", digest, previous))
        return f"active:{digest}"

    def _rollback(self, reason: str, digest: str) -> str:
        self.log.append(("rollback", reason, digest))
        return f"kept:{self.slots[self.active]}"
# --8<-- [end:ab_slots]


# --8<-- [start:drift]
def config_drift(expected: dict, reported: dict) -> dict:
    keys = expected.keys() | reported.keys()
    return {k: (expected.get(k), reported.get(k)) for k in sorted(keys)
            if expected.get(k) != reported.get(k)}
# --8<-- [end:drift]
