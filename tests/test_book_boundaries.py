"""Boundary cases discussed in Chapters 6, 8, and 13."""
from awsm.ble import ZoneReport, crossing_occupancy, crossing_action
from awsm.control import check_command
from awsm.uncertainty import OperatingPoint, decide


def test_missing_or_invalid_window_is_partial():
    for age in (-1, 3.01, float("nan"), float("inf"), None):
        reports = [] if age is None else [ZoneReport("rx", "one", "inside", age)]
        occupancy = crossing_occupancy(reports, 3.0)
        assert occupancy == {"badges_inside": 0, "confidence": "partial"}
        assert crossing_action(occupancy) == "creep_and_rely_on_scanner"


def test_fresh_inside_report_has_priority_over_unknown():
    reports = [ZoneReport("rx", "one", "inside", 3.0),
               ZoneReport("ry", "two", "unknown", 0.4)]
    assert crossing_action(crossing_occupancy(reports, 3.0)) == "yield_at_crossing"


def test_cost_tie_does_not_auto_accept():
    point = OperatingPoint(0.95, "review", "v1")
    for score in (0.95, 1.01, float("nan")):
        assert decide(score, point) == "abstain_and_reobserve"
    assert decide(0.951, point) == "continue_within_validated_scope"


def test_invalid_speed_or_budget_is_rejected():
    for speed, budget in [(float("nan"), 1), (1, float("inf"))]:
        assert not check_command(speed, 100, max_speed_mps=budget, max_duration_ms=100)[0]
