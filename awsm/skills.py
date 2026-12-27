"""Chapter 14: agents, skills, and plans.

A language model (or any planner) may *propose* a plan. The skill contract
decides whether the plan may run, and the ledger decides where a restarted
robot resumes.
"""

from dataclasses import dataclass


# --8<-- [start:contract]
SKILLS = {
    "observe":      {"needs": set(),              "gives": {"fresh_state"}},
    "read_label":   {"needs": {"fresh_state"},    "gives": {"label_ok"}},
    "pick_tote":    {"needs": {"label_ok"},       "gives": {"tote_held"}},
    "navigate":     {"needs": {"tote_held"},      "gives": {"at_bay"}},
    "place_tote":   {"needs": {"at_bay"},         "gives": {"tote_placed"}},
    "request_help": {"needs": set(),              "gives": set()},
}


def validate_plan(plan: list[str]) -> tuple[bool, str]:
    facts: set[str] = set()
    for i, step in enumerate(plan):
        skill = SKILLS.get(step)
        if skill is None:
            return False, f"step {i}: unknown skill {step!r}"
        missing = skill["needs"] - facts
        if missing:
            return False, f"step {i}: {step} needs {sorted(missing)}"
        facts |= skill["gives"]
    return True, "plan satisfies the contract"
# --8<-- [end:contract]


# --8<-- [start:ledger]
@dataclass(frozen=True)
class LedgerEntry:
    task_id: str
    stage: str
    evidence_id: str


class TaskLedger:
    """Append-only. A stage is recorded only after its evidence exists."""

    def __init__(self) -> None:
        self.entries: list[LedgerEntry] = []

    def record(self, task_id: str, stage: str, evidence_id: str) -> None:
        self.entries.append(LedgerEntry(task_id, stage, evidence_id))

    def resume_point(self, task_id: str) -> dict:
        done = [e for e in self.entries if e.task_id == task_id]
        if not done:
            return {"resume_at": "observe", "reobserve_first": True}
        last = done[-1]
        return {"last_stage": last.stage, "evidence": last.evidence_id,
                "reobserve_first": True}   # the world moved while we were down
# --8<-- [end:ledger]
