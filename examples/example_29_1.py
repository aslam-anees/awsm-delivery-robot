"""Compare a two-stage sensor calibration with its folded linear layer."""
import torch
from torch import nn


def calibration():
    # One affine correction per channel, then a weighted score.
    layer = nn.Linear(3, 1).eval()
    with torch.no_grad():
        layer.weight.copy_(torch.tensor([[0.6, 0.3, 0.1]]))
        layer.bias.fill_(-0.2)
    gain = torch.tensor([1.2, 0.8, 1.0])
    offset = torch.tensor([-0.1, 0.05, 0.0])
    folded = nn.Linear(3, 1).eval()
    with torch.no_grad():
        folded.weight.copy_(layer.weight * gain)
        folded.bias.copy_(layer.bias + layer.weight @ offset)
    return lambda x: layer(x * gain + offset), folded


if __name__ == "__main__":
    original, folded = calibration()
    samples = torch.linspace(-1, 1, 99).reshape(33, 3)
    with torch.no_grad():
        torch.testing.assert_close(original(samples), folded(samples))
    print("33 calibration cases passed")
