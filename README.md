# awsm: a complete delivery robot, one chapter at a time

Companion code for *Physical AI: The Duality of Agentic and Robotic Autonomy*

awsm is the indoor delivery robot that runs through the book. It carries totes
from a packing bench at the simulated warehouse, across a staffed
pedestrian crossing, to four surveyed bays (N1 to N4) on two corridors (C1 and
C2). Listings are extracted from this repository. Runnable examples produce their
listed output; ROS, C and ExecuTorch sketches require external tooling.

The robot is simulated. The decisions are real: the same permit, cadence,
label, BLE, perception, envelope, safety, recovery, trace, and evaluation code
that each chapter explains runs together in `awsm/mission.py`, one delivery at
a time.

## Quick start

Python 3.10 or later. No third-party packages are needed for the robot itself.

```
python -m pip install -e ".[dev,experiments]"
python run_shift.py --trace runs/shift.jsonl
python replay.py runs/shift.jsonl t-0057
python examples/example_3_2.py
python -m pytest -q
```

`run_shift.py` simulates 200 trips (seed 7) and prints the shift report the
book uses in Appendix E: deliveries, assists by cause, Wilson intervals per
corridor, assists per 1,000 deliveries, and cost per useful delivery.
`replay.py` reruns every recorded motion decision for one task from the trace
and checks that the code still makes the same call.

For Chapter 20, [rehearse an update in Docker or Python](rollout/README.md). Change one freshness limit to see why a candidate that boots can still fail its task probe.

## Layout

| Path | What it is |
| --- | --- |
| `awsm/` | The robot. One module per concern; listing regions are marked `# --8<-- [start:name]`. |
| `awsm/mission.py` | The integrated loop: `control_cycle` (Chapter 1) and `deliver` (Appendix E). |
| `examples/example_X_Y.py` | Python drivers for most examples. The two NumPy experiments live in experiments/. |
| `experiments/` | The two numpy experiments (Examples 3-5 and 7-5). `pip install -e ".[experiments]"`. |
| `reference/` | Sketches that need hardware or heavy toolchains: Go fleet endpoint, Rust watchdog, C microcontroller fallback, model export pipeline, OpenTelemetry span (Examples 15-4 to 15-7, 17-3). Not run in CI. |
| `tools/build_listings.py` | Regenerates every listing and output in the book from this tree. |
| `tests/` | Behavior tests, plus a test that runs the standalone Python drivers without external toolchains. |

## Chapter map

| Chapter | Module | What awsm gains |
| --- | --- | --- |
| 1 | `mission.control_cycle`, `evidence` | A supervised motion step that assumes every part can fail |
| 2 | `autonomy` | Scoped, expiring delivery permits |
| 3 | `cadence` | The 3:1:3 inference cadence, action-chunk expiry, newest-frame slot |
| 4 | `odd` | The operating-domain gate (wet floor, freight elevator, payload, lighting) |
| 5 | `sensors`, `labels` | Sensor eligibility, time pairing, Kalman and complementary filters, tote labels |
| 6 | `ble` | Crossing occupancy from BLE without tracking people |
| 7 | `perception` | Versioned calibration, workspace bounds, state age, pose updates |
| 8 | `uncertainty` | Abstention, disagreement, risk-coverage threshold selection |
| 9, 10 | `episodes` | Episode validation, grouped splits, label lineage |
| 11 | `sim` | Floor-friction and payload sweeps; the seeded trip generator |
| 12 | `compile` | Compiled rules, disagreement checks, a bounded cadence tuner |
| 13 | `control` | Recovery states, reject-not-clamp envelope, stopping distance |
| 14 | `skills` | Skill contracts and a resumable task ledger |
| 15 | `compute` | Latency budget, stale-result rejection, release gate, idempotent batches, circuit breaker |
| 16 | `navigation` | Dead reckoning with growing uncertainty and fiducial fixes |
| 17 | `trace` | Deterministic events, correlation, replay |
| 18 | `evaluation` | Rule of three, Wilson intervals, stratified results |
| 19 | `safety` | A stop that does not depend on the planner |
| 20 | `fleet` | Canary expansion, A/B slots, configuration drift |
| 21 | `agent_policy` | Tool gates for the coding agent that maintains this repository |
| 22 | `exposure` | Rates that travel with their exposure and an upper bound |
| 23 | `scope` | Accept only tested tasks |
| 24 | `economics` | Cost per useful delivery, including human assists |
| 25 | `hardware` | Illustrative hardware register and power allowance |
| 26 | `buses` | Teaching diagnostics for a bus window |
| 27 | `kinematics` | Planar two-link geometry and Jacobian |
| 28 | `ros2_bridge`, `launch/`, `description/` | ROS 2 and URDF sketches |
| 29 | `edge` | Model memory gate and quantization examples |
| 30 | `coordination` | Teaching assignment, wait-cycle and crossing models |
| 31 | `reflex` | Illustrative local protective decision |
| App. C | `patterns`, `ble.ZoneDebouncer` | Reusable patterns not used elsewhere |

## What this code is not

It is not robot firmware. There are no drivers, no real-time scheduling, no
authentication, and no certified safety function. The safety module shows where
the boundary sits; on a real robot that boundary is hardware and a safety PLC,
validated under your product's safety process.

## Part VII teaching scope

The hardware values, bus thresholds, timing budgets and model sizes are
illustrative. The bus monitor does not configure a link or perform recovery.
The planar kinematics omit collision checks, calibration and hardware limits.
The assignment example assumes a finite square cost matrix. The crossing
model runs in one process and does not implement distributed leases,
fencing, independent occupancy sensing or safety certification.

The ROS examples require a ROS 2 installation and a separately installed
`awsm_description` package containing the provided xacro. To run the optional Chapter 29 experiment, use an isolated environment
with ExecuTorch and its compatible PyTorch build. From the project root run
`python examples/example_29_1.py` and `python examples/example_29_2.py`.
The second command writes calibration.pte in the working directory and
checks 99 readings with the host runtime. This does not measure an NPU.
Chapter 15's export adapter requires device-specific measurement and signing.

## Checking the manuscript against the code

The bundled `book-listings.json` records the source paths, listing text, and available output for all 86 examples. With the development and experiment extras installed, run the following from this directory.

```sh
python -m pytest -q
python tools/build_listings.py regenerated.json
```

Compare the two JSON files after a change. The generator runs 74 commands. Examples 3-1 and E-1 are excerpts from the simulation. Examples 15-4 through 15-7, 17-3, 28-1, 28-2, 28-4, 29-1, and 29-2 are supplied as source only. The ROS 2 description package is under `awsm_description/`. The default simulation runs entirely in Python.

For the C boundary, build the small host check with
`cc -std=c11 tools/check_action.c -o check_action && ./check_action`.
It checks stale input, invalid scores, a failed runtime and the threshold.
The host check makes no claim about a motor driver.

## License

Version 0.1.0 is available under [Apache 2.0](LICENSE). This simulator is for teaching and evaluation. It has no hardware safety certification.
