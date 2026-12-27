import math

import pytest

from awsm.buses import BusWindow, assess
from awsm.coordination import Crossing, find_cycle, hungarian
from awsm.edge import BoardBudget, ModelArtifact, arena_gate
from awsm.kinematics import forward, jacobian
from awsm.reflex import tote_drop_reflex


def test_bus_window_distinguishes_stale_and_bus_off():
    assert assess(BusWindow(100, 0, False, 100)) == "healthy"
    assert assess(BusWindow(100, 0, False, 101)) == "hold_for_fresh_data"
    assert assess(BusWindow(100, 3, False, 20)) == "degraded"
    assert assess(BusWindow(100, 0, True, 20)) == "stop_and_recover"


def test_planar_jacobian_matches_finite_difference():
    l1, l2, q1, q2 = 0.28, 0.22, 0.4, 0.8
    j = jacobian(l1, l2, q1, q2)
    h = 1e-6
    for col in range(2):
        plus, minus = [q1, q2], [q1, q2]
        plus[col] += h
        minus[col] -= h
        a, b = forward(l1, l2, *plus), forward(l1, l2, *minus)
        for row in range(2):
            assert j[row][col] == pytest.approx((a[row] - b[row]) / (2*h), abs=1e-9)
    singular = jacobian(l1, l2, q1, 0)
    assert singular[0][0]*singular[1][1] - singular[0][1]*singular[1][0] == pytest.approx(0)


@pytest.mark.parametrize("q2", [0.8, -0.8])
def test_two_link_inverse_branches_round_trip(q2):
    l1, l2, q1 = 0.28, 0.22, 0.4
    x, y = forward(l1, l2, q1, q2)
    c2 = (x*x + y*y - l1*l1 - l2*l2) / (2*l1*l2)
    angle = math.copysign(math.acos(c2), q2)
    shoulder = math.atan2(y, x) - math.atan2(l2*math.sin(angle), l1+l2*math.cos(angle))
    assert forward(l1, l2, shoulder, angle) == pytest.approx((x, y))


def test_assignment_and_crossing_expiry():
    assignment, cost = hungarian([[9, 2, 7], [6, 4, 3], [5, 8, 1]])
    assert assignment == [1, 0, 2] and cost == 9
    with pytest.raises(ValueError):
        hungarian([[1, 2]])
    assert find_cycle({"a": "b", "b": "a"}) == ["a", "b", "a"]
    crossing = Crossing()
    crossing.request("a", 0, True)
    crossing.enter("a", 0)
    assert crossing.request("b", 30_000, False).startswith("wait: expired")
    crossing.release("a")
    assert crossing.request("b", 35_000, True).startswith("granted")


def test_edge_budget_and_reflex_boundaries():
    model = ModelArtifact("test", "board", ("CONV_2D",), 100, "int8", 1)
    assert arena_gate(model, BoardBudget("other", 100)) == "reject:board_mismatch"
    assert arena_gate(model, BoardBudget("board", 99)) == "reject:arena_budget"
    assert tote_drop_reflex(True, 2.9).fired is False
    assert tote_drop_reflex(True, -3.0).stop_output == "hold"
    assert tote_drop_reflex(False, 0).reason == "load_invalid"


def test_inverse_rejects_unreachable_target():
    from awsm.kinematics import inverse
    with pytest.raises(ValueError):
        inverse(0.28, 0.22, 0.51, 0)
    for q1, q2 in inverse(0.28, 0.22, 0.30, 0.20):
        assert forward(0.28, 0.22, q1, q2) == pytest.approx((0.30, 0.20))
