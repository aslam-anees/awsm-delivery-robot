"""Regression checks for the seeded Chapter 7 experiment."""
import pytest

pytest.importorskip("numpy")
from experiments.jepa_collapse import train


def test_a_low_loss_can_hide_collapse():
    mse, spread, s2, r2 = train(False, 0)
    assert mse < 1e-6 and spread < 1e-4 and s2 < .001 and r2 < .1


def test_ema_preserves_two_readable_directions():
    _, spread, s2, r2 = train(True, 0)
    assert spread > .1 and s2 > 1 and .9 < r2 <= 1


def test_spread_alone_can_hide_a_weak_second_direction():
    _, spread, s2, r2 = train(False, 1)
    assert spread > .9 and s2 < .02 and .4 < r2 < .8
