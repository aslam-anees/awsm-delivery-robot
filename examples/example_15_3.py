from awsm.compute import CandidateReport, release_gate

fp32 = CandidateReport(task_score=0.962, p99_latency_ms=41.0, peak_memory_mb=610)
int8 = CandidateReport(task_score=0.955, p99_latency_ms=19.5, peak_memory_mb=240)
bad8 = CandidateReport(task_score=0.931, p99_latency_ms=18.9, peak_memory_mb=238)
for name, candidate in (("int8", int8), ("int8 (bad calibration)", bad8)):
    failures = release_gate(fp32, candidate, max_score_loss=0.01,
                            latency_budget_ms=35, memory_budget_mb=512)
    print(f"{name:24s}", failures or "eligible for signing")
