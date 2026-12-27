"""Chapter 3: sweep inference stride against transient-event misses (needs numpy)."""

import numpy as np

rng = np.random.default_rng(7)
phase = rng.random(10_000)             # where in the stride a transient lands
strides = np.array([1, 2, 3, 4, 6])    # run the model on every Nth frame
frame_ms = 1000 / 30
event_ms = 80                          # how long the transient stays visible
model_ms = 42

wait_ms = phase[:, None] * strides * frame_ms
detected = wait_ms <= event_ms
miss = 1.0 - detected.mean(axis=0)
latency = np.nanmean(np.where(detected, wait_ms, np.nan), axis=0) + model_ms

print("stride  calls/s  mean_latency_ms  miss_rate")
for n, lat, m in zip(strides, latency, miss):
    print(f"{n:>6}  {30 / n:>7.1f}  {lat:>15.1f}  {m:>9.3f}")
