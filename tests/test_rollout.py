"""Exercise the same entry point as the Chapter 20 replay container."""
import subprocess
import sys
from pathlib import Path

from awsm.trace import TraceLog
from rollout.__main__ import task_probe

ROOT = Path(__file__).resolve().parents[1]


def probe(*args):
    return subprocess.run([sys.executable, "-B", "-m", "rollout", *args],
                          cwd=ROOT, capture_output=True, text=True)


def test_canary_proposes_expansion():
    result = probe()
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines()[-2:] == ["active:rel-42", "propose_next_cohort"]


def test_stale_frame_blocks_activation():
    result = probe("--max-age-ms", "150")
    assert result.returncode == 1, result.stderr
    assert "140 ms  recorded=refresh  candidate=continue" in result.stdout
    assert result.stdout.splitlines()[-2:] == ["kept:rel-41", "rollback:task_probe"]


def test_missing_evidence_cannot_pass():
    events = TraceLog.load(ROOT / "rollout" / "t-0057.jsonl")
    assert not task_probe([], 100)
    assert not task_probe(events[:1], 100)
    assert not task_probe(events[::-1], 100)
    assert not task_probe([events[0], events[0]], 100)
