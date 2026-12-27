from dataclasses import dataclass

@dataclass(frozen=True)
class ModelArtifact:
    name: str
    board: str
    operator_set: tuple[str, ...]
    arena_bytes: int
    quantization: str
    measured_latency_ms: float

@dataclass(frozen=True)
class BoardBudget:
    board: str
    arena_budget_bytes: int

def arena_gate(model: ModelArtifact, budget: BoardBudget) -> str:
    if model.board != budget.board:
        return "reject:board_mismatch"
    if model.arena_bytes > budget.arena_budget_bytes:
        return "reject:arena_budget"
    return "eligible_for_target_test"

