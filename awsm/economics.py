"""Chapter 24: cost per useful delivery, with the people included."""


# --8<-- [start:economics]
def cost_per_useful_delivery(fixed_costs: dict[str, float], useful_deliveries: int,
                             assist_minutes: float, labor_per_minute: float) -> dict:
    """A delivery is useful when the tote reached the right bay, verified.
    Human assists are a cost of the robot, not a separate budget line."""
    if useful_deliveries <= 0:
        raise ValueError("no useful deliveries: the unit cost is undefined")
    assist_cost = assist_minutes * labor_per_minute
    total = sum(fixed_costs.values()) + assist_cost
    return {"total": round(total, 2), "assist_cost": round(assist_cost, 2),
            "per_useful_delivery": round(total / useful_deliveries, 2)}
# --8<-- [end:economics]
