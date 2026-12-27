"""Example 15-7. The target adapter supplies measurement and signing."""
from hashlib import sha256

import torch
from executorch.exir import to_edge_transform_and_lower
from awsm.compute import release_gate


def build_candidate(model, sample, holdout, target, baseline):
    graph = torch.export.export(model.eval(), (sample,))
    edge = to_edge_transform_and_lower(
        graph, partitioner=[target.partitioner()]
    )
    data = edge.to_executorch().buffer
    digest = sha256(data).hexdigest()
    report = target.measure(data, holdout)
    failures = release_gate(
        baseline, report, max_score_loss=0.01,
        latency_budget_ms=target.latency_budget_ms,
        memory_budget_mb=target.memory_budget_mb,
    )
    if failures:
        raise ValueError(failures)
    target.verify_manifest(digest)
    return target.sign(data)
