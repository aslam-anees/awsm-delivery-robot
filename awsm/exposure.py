"""Chapter 22: a rate without its exposure is not a safety claim."""

from awsm.evaluation import rule_of_three


# --8<-- [start:exposure]
def rate_report(events: int, exposure: float, unit: str, per: float,
                *, period: str, source: str) -> dict:
    if exposure <= 0:
        raise ValueError("exposure must be positive")
    report = {"period": period, "source": source, "events": events,
              "exposure": f"{exposure:,.0f} {unit}",
              "rate": f"{events / exposure * per:.2f} per {per:,.0f} {unit}"}
    if events == 0:
        bound = rule_of_three(int(exposure)) * per
        report["upper_95"] = f"<= {bound:.2f} per {per:,.0f} {unit} (rule of three)"
    return report
# --8<-- [end:exposure]
