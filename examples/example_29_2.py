"""Export and run a batch of three-channel sensor readings on the CPU."""
from pathlib import Path

import torch
from executorch.backends.xnnpack.partition.xnnpack_partitioner import (
    XnnpackPartitioner,
)
from executorch.exir import to_edge_transform_and_lower
from executorch.runtime import Runtime

from example_29_1 import calibration


def export_and_check(path):
    original, model = calibration()
    x = torch.linspace(-1, 1, 99).reshape(33, 3)
    graph = torch.export.export(model, (x,))
    edge = to_edge_transform_and_lower(
        graph, partitioner=[XnnpackPartitioner()]
    )
    path.write_bytes(edge.to_executorch().buffer)
    runtime = Runtime.get()
    program = runtime.load_program(str(path))
    forward = program.load_method("forward")
    for batch in (x, x.flip(0), torch.zeros_like(x)):
        actual = forward.execute([batch])[0]
        torch.testing.assert_close(actual, original(batch))
    print("99 readings passed on the host")


if __name__ == "__main__":
    export_and_check(Path("calibration.pte"))
