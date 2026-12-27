"""Chapter 8: a model that knows what it does not know."""

from dataclasses import dataclass


# --8<-- [start:abstain]
@dataclass(frozen=True)
class OperatingPoint:
    threshold: float      # chosen on held-out data from the deployment site
    owner: str            # who may change it
    version: str          # logged with every decision that used it


def break_even_threshold(review_cost: float, error_cost: float) -> float:
    # Acting costs (1 - p) * error_cost; asking costs review_cost.
    # Act only when p beats the break-even point. Assumes a calibrated p.
    return 1.0 - review_cost / error_cost


def decide(score: float, point: OperatingPoint) -> str:
    if 0.0 <= point.threshold < score <= 1.0:
        return "continue_within_validated_scope"
    return "abstain_and_reobserve"
# --8<-- [end:abstain]


# --8<-- [start:consensus]
def consensus(labels: tuple[str, ...]) -> tuple[str, str | None]:
    distinct = set(labels)
    if "unknown" in distinct:
        return "abstained", None
    if len(distinct) == 1:
        return "agree", labels[0]
    return "disagree", None
# --8<-- [end:consensus]


# --8<-- [start:coverage]
def risk_coverage(rows: list[tuple[float, bool]],
                  threshold: float) -> tuple[float, float]:
    """rows: (confidence, was_correct). Returns (coverage, selective_risk)."""
    answered = [ok for score, ok in rows if score >= threshold]
    coverage = len(answered) / len(rows) if rows else 0.0
    risk = (answered.count(False) / len(answered)) if answered else 0.0
    return round(coverage, 3), round(risk, 3)


def choose_threshold(rows: list[tuple[float, bool]], max_risk: float,
                     candidates: tuple[float, ...]) -> float | None:
    """Lowest threshold (most coverage) whose selective risk is acceptable."""
    for threshold in sorted(candidates):
        coverage, risk = risk_coverage(rows, threshold)
        if coverage > 0 and risk <= max_risk:
            return threshold
    return None
# --8<-- [end:coverage]
