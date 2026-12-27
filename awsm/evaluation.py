"""Chapter 18: evaluation beyond a single score."""

import math


# --8<-- [start:bounds]
def rule_of_three(trials: int) -> float:
    """Approximate 95% upper bound on the failure rate after zero failures."""
    if trials <= 0:
        raise ValueError("trials must be positive")
    return min(1.0, 3.0 / trials)


def wilson_interval(failures: int, trials: int,
                    z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a failure proportion (works for zero failures)."""
    if trials <= 0:
        raise ValueError("trials must be positive")
    p = failures / trials
    denom = 1 + z * z / trials
    centre = (p + z * z / (2 * trials)) / denom
    half = z * math.sqrt(p * (1 - p) / trials + z * z / (4 * trials * trials)) / denom
    return round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)
# --8<-- [end:bounds]


# --8<-- [start:strata]
def by_stratum(results: list[dict], key: str) -> dict[str, dict]:
    """Report each stratum separately so a pooled rate cannot hide one corridor."""
    table: dict[str, dict] = {}
    for r in results:
        row = table.setdefault(r[key], {"trials": 0, "assists": 0})
        row["trials"] += 1
        row["assists"] += int(r["assists"] > 0)
    for row in table.values():
        row["assist_rate"] = round(row["assists"] / row["trials"], 3)
        row["wilson_95"] = wilson_interval(row["assists"], row["trials"])
    return dict(sorted(table.items()))
# --8<-- [end:strata]
