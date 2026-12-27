"""Chapter 4: the operating design domain is a gate, not a slide."""

from dataclasses import dataclass, field


# --8<-- [start:odd]
@dataclass(frozen=True)
class OperatingDomain:
    corridors: frozenset[str] = frozenset({"C1", "C2"})
    bays: frozenset[str] = frozenset({"N1", "N2", "N3", "N4"})
    excluded: frozenset[str] = frozenset({"freight_elevator", "forklift_lane"})
    required: frozenset[str] = frozenset(
        {"mapped_route", "lighting_ok", "local_stop_ready"})
    max_payload_kg: float = 8.0


def evaluate_domain(domain: OperatingDomain, route: list[str], bay: str,
                    payload_kg: float, conditions: dict) -> tuple[bool, list[str]]:
    reasons = []
    for segment in route:
        if segment in domain.excluded:
            reasons.append(f"excluded:{segment}")
        elif segment not in domain.corridors:
            reasons.append(f"unsurveyed:{segment}")
    if bay not in domain.bays:
        reasons.append(f"unknown_bay:{bay}")
    if payload_kg > domain.max_payload_kg:
        reasons.append("payload_over_limit")
    reasons += sorted(f"unmet:{name}" for name in domain.required
                      if not conditions.get(name, False))
    return not reasons, reasons
# --8<-- [end:odd]


@dataclass
class DomainChange:
    """A change request: who owns it and what must be re-evaluated."""
    description: str
    owner: str
    reevaluate: list[str] = field(default_factory=list)
