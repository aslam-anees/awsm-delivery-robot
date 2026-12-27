"""Host-only tests for the examples. No hardware qualification implied."""
from dataclasses import replace

from awsm.compute import CandidateReport, release_gate


def test_nonfinite_timing_cannot_pass_the_signing_gate():
    measured = CandidateReport(0.99, 22, 100)
    for field in ("task_score", "p99_latency_ms", "peak_memory_mb"):
        for value in (float("nan"), float("inf"), -1):
            bad = replace(measured, **{field: value})
            assert release_gate(measured, bad, max_score_loss=0.01,
                                latency_budget_ms=30, memory_budget_mb=160) == [
                                    "invalid_measurement"
                                ]
