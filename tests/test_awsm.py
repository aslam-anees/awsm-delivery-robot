import os
import subprocess
import sys
from pathlib import Path

import pytest

from awsm.ble import window_token
from awsm.cadence import InferenceCadence
from awsm.compile import CadenceTuner, MeanBandit
from awsm.control import check_command, next_state
from awsm.evaluation import wilson_interval
from awsm.sensors import Kalman1D
from awsm.trace import TraceLog, replay

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_shift  # noqa: E402


def test_pure_python_kalman_matches_matrix_form():
    np = pytest.importorskip("numpy")
    dt, r = 0.1, 0.04
    a = np.array([[1.0, dt], [0.0, 1.0]])
    h = np.array([[1.0, 0.0]])
    q = np.diag([0.002, 0.03])
    x, p = np.zeros((2, 1)), np.eye(2)
    k1d = Kalman1D(dt=dt, r=r)
    for z in (0.12, 0.19, 0.17, 0.31, 0.36, 0.30, 0.44):
        x, p = a @ x, a @ p @ a.T + q
        gain = p @ h.T / (h @ p @ h.T + r)
        x = x + gain * (z - (h @ x).item())
        p = (np.eye(2) - gain @ h) @ p
        pos, vel = k1d.step(z)
        assert pos == pytest.approx(x[0, 0], abs=1e-12)
        assert vel == pytest.approx(x[1, 0], abs=1e-12)


def test_shift_is_deterministic_and_matches_the_book():
    first, _ = run_shift.run(200, 7)
    second, _ = run_shift.run(200, 7)
    assert [r.status for r in first] == [r.status for r in second]
    statuses = [r.status for r in first]
    assert statuses.count("delivered") == 178
    assert statuses.count("delivered_with_assist") == 16
    assert statuses.count("refused") == 6


def test_trace_round_trips_and_every_task_replays(tmp_path):
    results, shift = run_shift.run(60, 7)
    path = tmp_path / "shift.jsonl"
    shift.trace.dump(str(path))
    events = TraceLog.load(str(path))
    assert [e.to_json() for e in events] == [e.to_json() for e in shift.trace.events]
    for task_id in {r.task_id for r in results}:
        assert all(same for _, _, same in replay(events, task_id))


def test_envelope_rejects_instead_of_clamping():
    assert check_command(0.7, 80, max_speed_mps=0.3, max_duration_ms=200) == (
        False, "speed_outside_envelope")
    assert check_command(-0.1, 80, max_speed_mps=0.3, max_duration_ms=200)[0]


def test_recovery_refuses_unknown_transitions():
    with pytest.raises(ValueError):
        next_state("protective_stop", "authorized")


def test_dropped_cadence_frame_falls_back_to_state_age():
    cadence = InferenceCadence()
    cadence.decide(0, 0, 0.0, "travel")
    cadence.record(0, 0.9, "travel")
    assert cadence.decide(3, 100, 0.0, "travel", dropped=True) == (False, "dropped_frame")
    assert cadence.decide(4, 133, 0.0, "travel") == (True, "state_too_old")


def test_disabled_tuner_stays_on_safe_stride_without_new_log_entries():
    log = []
    tuner = CadenceTuner(MeanBandit(), allowed=lambda s: True, log=log)
    tuner.observe(tuner.choose(sensors_fresh=True), success_rate=0.5, cost=0.0)
    entries = len(log)
    assert tuner.choose(sensors_fresh=True) == 1
    assert len(log) == entries


def test_badge_tokens_do_not_link_across_windows():
    assert window_token("badge-17", "w-000") == window_token("badge-17", "w-000")
    assert window_token("badge-17", "w-000") != window_token("badge-17", "w-001")


def test_wilson_interval_is_honest_about_zero_failures():
    low, high = wilson_interval(0, 100)
    assert low == 0.0 and 0.03 < high < 0.04


def test_every_example_runs():
    env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONIOENCODING="utf-8")
    for script in sorted((ROOT / "examples").glob("example_*.py")):
        if script.name in {"example_29_1.py", "example_29_2.py"}:
            continue  # Optional PyTorch and ExecuTorch integration tests.
        done = subprocess.run([sys.executable, str(script)], env=env, cwd=ROOT,
                              capture_output=True, text=True, timeout=60)
        assert done.returncode == 0, f"{script.name}: {done.stderr}"
