"""Build the book's code listings from the awsm source tree.

Every listing in the book is generated here: the module excerpt between
`# --8<-- [start:name]` and `# --8<-- [end:name]` markers, followed by the
example driver, followed by the captured output of actually running it.
If a listing in the book disagrees with the code, this script is wrong, not
the reader.

    python tools/build_listings.py listings.json
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# book listing id -> (caption, [(file, region or None)], command or None)
LISTINGS = {
    "1-1": ("Supervise one motion step and assume every part can fail",
            [("awsm/mission.py", "control_cycle"), ("examples/example_1_1.py", None)], "examples/example_1_1.py"),
    "1-2": ("Keep observation, inference, and verification separate",
            [("awsm/evidence.py", "evidence"), ("examples/example_1_2.py", None)], "examples/example_1_2.py"),
    "2-1": ("Check a scoped, expiring delivery permit",
            [("awsm/autonomy.py", "permit"), ("examples/example_2_1.py", None)], "examples/example_2_1.py"),
    "3-1": ("Run the model on a schedule, or sooner when the evidence changes",
            [("awsm/cadence.py", "cadence")], None),
    "3-2": ("Replay a camera stream through the cadence",
            [("examples/example_3_2.py", None)], "examples/example_3_2.py"),
    "3-3": ("Reject action chunks after their expiry",
            [("awsm/cadence.py", "chunk"), ("examples/example_3_3.py", None)], "examples/example_3_3.py"),
    "3-4": ("Keep the newest pending camera frame",
            [("awsm/cadence.py", "slot"), ("examples/example_3_4.py", None)], "examples/example_3_4.py"),
    "3-5": ("Sweep cadence against transient-event misses",
            [("experiments/cadence_sweep.py", None)], "experiments/cadence_sweep.py"),
    "4-1": ("Evaluate awsm's operating-domain gate",
            [("awsm/odd.py", "odd"), ("examples/example_4_1.py", None)], "examples/example_4_1.py"),
    "5-1": ("Choose a sensor from the decision",
            [("awsm/sensors.py", "eligible"), ("examples/example_5_1.py", None)], "examples/example_5_1.py"),
    "5-2": ("Pair camera and force samples only within a time tolerance",
            [("awsm/sensors.py", "pair"), ("examples/example_5_2.py", None)], "examples/example_5_2.py"),
    "5-3": ("Approach only when the error bound fits inside the margin",
            [("awsm/sensors.py", "approach"), ("examples/example_5_3.py", None)], "examples/example_5_3.py"),
    "5-4": ("Run a two-state Kalman filter on wheel odometry",
            [("awsm/sensors.py", "kalman"), ("examples/example_5_4.py", None)], "examples/example_5_4.py"),
    "5-5": ("Blend gyro motion with accelerometer tilt",
            [("awsm/sensors.py", "complementary"), ("examples/example_5_5.py", None)], "examples/example_5_5.py"),
    "5-6": ("Parse a tote label with code before a model",
            [("awsm/labels.py", "labels"), ("examples/example_5_6.py", None)], "examples/example_5_6.py"),
    "6-1": ("Summarize a BLE window",
            [("awsm/ble.py", "summary"), ("examples/example_6_1.py", None)], "examples/example_6_1.py"),
    "6-2": ("Use hysteresis for a zone event",
            [("awsm/ble.py", "hysteresis"), ("examples/example_6_2.py", None)], "examples/example_6_2.py"),
    "6-3": ("Keep zone counts, not badge identities",
            [("awsm/ble.py", "aggregate"), ("examples/example_6_3.py", None)], "examples/example_6_3.py"),
    "6-4": ("Estimate crossing occupancy from short-lived tokens",
            [("awsm/ble.py", "occupancy"), ("examples/example_6_4.py", None)], "examples/example_6_4.py"),
    "7-1": ("Transform a point with a versioned calibration",
            [("awsm/perception.py", "calibration"), ("examples/example_7_1.py", None)], "examples/example_7_1.py"),
    "7-2": ("Check a transformed point against the workspace bounds",
            [("awsm/perception.py", "workspace"), ("examples/example_7_2.py", None)], "examples/example_7_2.py"),
    "7-3": ("Attach age to an object state",
            [("awsm/perception.py", "state_age"), ("examples/example_7_3.py", None)], "examples/example_7_3.py"),
    "7-4": ("Update a one-dimensional pose estimate with a measurement",
            [("awsm/perception.py", "pose"), ("examples/example_7_4.py", None)], "examples/example_7_4.py"),
    "7-5": ("Test for collapse with a held-out linear probe",
            [("experiments/jepa_collapse.py", None)], "experiments/jepa_collapse.py"),
    "8-1": ("Abstain when confidence is weak, from one owned operating point",
            [("awsm/uncertainty.py", "abstain"), ("examples/example_8_1.py", None)], "examples/example_8_1.py"),
    "8-2": ("Detect disagreement between models",
            [("awsm/uncertainty.py", "consensus"), ("examples/example_8_2.py", None)], "examples/example_8_2.py"),
    "8-3": ("Choose a threshold from a risk-coverage sweep",
            [("awsm/uncertainty.py", "coverage"), ("examples/example_8_3.py", None)], "examples/example_8_3.py"),
    "9-1": ("Validate a demonstration episode",
            [("awsm/episodes.py", "validate"), ("examples/example_9_1.py", None)], "examples/example_9_1.py"),
    "10-1": ("Split by episode group",
             [("awsm/episodes.py", "split"), ("examples/example_10_1.py", None)], "examples/example_10_1.py"),
    "10-2": ("Keep label revisions traceable",
             [("awsm/episodes.py", "labels"), ("examples/example_10_2.py", None)], "examples/example_10_2.py"),
    "11-1": ("Sweep floor friction and payload in simulation",
             [("awsm/sim.py", "slip"), ("examples/example_11_1.py", None)], "examples/example_11_1.py"),
    "12-1": ("Inspect a candidate feature boundary",
             [("awsm/compile.py", "boundary"), ("examples/example_12_1.py", None)], "examples/example_12_1.py"),
    "12-2": ("Compare a learned output with its compiled rule",
             [("awsm/compile.py", "disagree"), ("examples/example_12_2.py", None)], "examples/example_12_2.py"),
    "12-3": ("Tune observation cadence inside a fixed envelope",
             [("awsm/compile.py", "tuner"), ("examples/example_12_3.py", None)], "examples/example_12_3.py"),
    "13-1": ("Use an explicit recovery state",
             [("awsm/control.py", "recovery"), ("examples/example_13_1.py", None)], "examples/example_13_1.py"),
    "13-2": ("Reject a command outside the control envelope",
             [("awsm/control.py", "envelope"), ("awsm/control.py", "stopping"),
              ("examples/example_13_2.py", None)], "examples/example_13_2.py"),
    "13-3": ("Require a measured outcome before advancing the task",
             [("awsm/control.py", "advance"), ("examples/example_13_3.py", None)], "examples/example_13_3.py"),
    "14-1": ("Validate plan steps against skill contracts",
             [("awsm/skills.py", "contract"), ("examples/example_14_1.py", None)], "examples/example_14_1.py"),
    "14-2": ("Persist a resumable task state",
             [("awsm/skills.py", "ledger"), ("examples/example_14_2.py", None)], "examples/example_14_2.py"),
    "15-1": ("Check a staged latency budget",
             [("awsm/compute.py", "budget"), ("examples/example_15_1.py", None)], "examples/example_15_1.py"),
    "15-2": ("Reject results computed from a stale frame",
             [("awsm/compute.py", "fresh_result"), ("examples/example_15_2.py", None)], "examples/example_15_2.py"),
    "15-3": ("Gate a quantized candidate on held-out score, latency, and memory",
             [("awsm/compute.py", "release_gate"), ("examples/example_15_3.py", None)], "examples/example_15_3.py"),
    "15-4": ("Go: health-aware fleet endpoint and expiring command lease",
             [("reference/plan_handler.go", None)], None),
    "15-5": ("Rust: heartbeat watchdog with an explicit safe-stop result",
             [("reference/watchdog.rs", None)], None),
    "15-6": ("Check freshness before using a model result in C",
             [("reference/choose_action.c", None)], None),
    "15-7": ("Lower an ExecuTorch candidate and gate the measured bytes",
             [("reference/export_pipeline.py", None)], None),
    "15-8": ("Idempotent receiver for a bounded action batch",
             [("awsm/compute.py", "receiver"), ("examples/example_15_8.py", None)], "examples/example_15_8.py"),
    "15-9": ("Circuit breaker with an edge fallback",
             [("awsm/compute.py", "breaker"), ("examples/example_15_9.py", None)], "examples/example_15_9.py"),
    "16-1": ("Propagate position uncertainty during dead reckoning",
             [("awsm/navigation.py", "dead_reckoning"), ("examples/example_16_1.py", None)], "examples/example_16_1.py"),
    "17-1": ("Write deterministic events and correlate them by task",
             [("awsm/trace.py", "event"), ("awsm/trace.py", "correlate"),
              ("examples/example_17_1.py", None)], "examples/example_17_1.py"),
    "17-2": ("Replay a decision from a recorded shift",
             [("awsm/trace.py", "replay"), ("examples/example_17_2.py", None)], "examples/example_17_2.py"),
    "17-3": ("Trace a planner call and record request age",
             [("reference/planner_span.py", None)], None),
    "18-1": ("Report zero failures with an honest upper bound",
             [("awsm/evaluation.py", "bounds"), ("examples/example_18_1.py", None)], "examples/example_18_1.py"),
    "19-1": ("Keep the stop independent of the planner",
             [("awsm/safety.py", "safety"), ("examples/example_19_1.py", None)], "examples/example_19_1.py"),
    "20-1": ("Expand a canary only after evidence",
             [("awsm/fleet.py", "canary"), ("examples/example_20_1.py", None)], "examples/example_20_1.py"),
    "20-2": ("Activate a release in an A/B slot and check configuration drift",
             [("awsm/fleet.py", "ab_slots"), ("awsm/fleet.py", "drift"),
              ("examples/example_20_2.py", None)], "examples/example_20_2.py"),
    "21-1": ("Gate coding-agent tools by risk",
             [("awsm/agent_policy.py", "tool_gate"), ("examples/example_21_1.py", None)], "examples/example_21_1.py"),
    "22-1": ("Keep exposure and outcomes together",
             [("awsm/exposure.py", "exposure"), ("examples/example_22_1.py", None)], "examples/example_22_1.py"),
    "23-1": ("Accept a task only within the tested scope",
             [("awsm/scope.py", "scope"), ("examples/example_23_1.py", None)], "examples/example_23_1.py"),
    "24-1": ("Calculate cost per useful delivery, including assists",
             [("awsm/economics.py", "economics"), ("examples/example_24_1.py", None)], "examples/example_24_1.py"),
    "C-1": ("Debounce a BLE zone transition",
            [("awsm/ble.py", "debouncer"), ("examples/example_C_1.py", None)], "examples/example_C_1.py"),
    "C-2": ("Require fresh, framed pose evidence",
            [("awsm/patterns.py", "pose_evidence"), ("examples/example_C_2.py", None)], "examples/example_C_2.py"),
    "C-3": ("Compare requested and measured motion",
            [("awsm/patterns.py", "motion_result"), ("examples/example_C_3.py", None)], "examples/example_C_3.py"),
    "C-4": ("Bound an adaptive gain before publishing it",
            [("awsm/patterns.py", "publish_gain"), ("examples/example_C_4.py", None)], "examples/example_C_4.py"),
    "C-5": ("Reject an observation after its evidence expires",
            [("awsm/patterns.py", "observation"), ("examples/example_C_5.py", None)], "examples/example_C_5.py"),
    "E-1": ("One delivery, end to end",
            [("awsm/mission.py", "deliver")], None),
    "E-2": ("Run a simulated night shift",
            [], "run_shift.py --trace runs/shift.jsonl"),
    "E-3": ("Replay one delivery from the shift trace",
            [], "replay.py runs/shift.jsonl t-0057"),
}


LISTINGS.update({
    '25-1': ('Estimate shift energy from operating-state assumptions', [('examples/example_25_1.py', None)], 'examples/example_25_1.py'),
    '25-2': ('Print the hardware register and an illustrative power allowance', [('awsm/hardware.py', None), ('examples/example_25_2.py', None)], 'examples/example_25_2.py'),
    '26-1': ('Count fresh and stale load-cell messages in a sample window', [('examples/example_26_1.py', None)], 'examples/example_26_1.py'),
    '26-2': ('Classify a bus window before using its latest value', [('awsm/buses.py', None), ('examples/example_26_2.py', None)], 'examples/example_26_2.py'),
    '27-1': ("Compute a planar arm's forward pose and Jacobian", [('awsm/kinematics.py', 'planar'), ('examples/example_27_1.py', None)], 'examples/example_27_1.py'),
    '27-2': ('Check reach, solve both elbow branches, and quantify angular error', [('examples/example_27_2.py', None)], 'examples/example_27_2.py'),
    '28-1': ('Start robot_state_publisher with a versioned description', [('awsm/launch/bringup.launch.py', None)], None),
    '28-2': ('Measure image age and refuse stale camera samples in rclpy', [('awsm/ros2_bridge.py', None)], None),
    '28-3': ('Refuse frames outside the freshness window', [('examples/example_28_3.py', None)], 'examples/example_28_3.py'),
    '28-4': ('Describe a base wheel and one arm joint in URDF', [('awsm/description/awsm.urdf', None)], None),
    '29-1': ('Fold sensor calibration into a linear layer', [('examples/example_29_1.py', None)], None),
    '29-2': ('Export and check the folded layer with ExecuTorch', [('examples/example_29_2.py', None)], None),
    '29-3': ('Calculate an illustrative INT8 scale and zero-point', [('examples/example_29_3.py', None)], 'examples/example_29_3.py'),
    '29-4': ('Record an edge model and reject an oversized arena', [('awsm/edge.py', None), ('examples/example_29_4.py', None)], 'examples/example_29_4.py'),
    '30-1': ('Solve a one-to-one assignment with the Hungarian method', [('awsm/coordination.py', 'assignment'), ('examples/example_30_1.py', None)], 'examples/example_30_1.py'),
    '30-2': ('Detect a wait cycle and gate crossing entry with an expiring reservation', [('awsm/coordination.py', 'crossing'), ('examples/example_30_2.py', None)], 'examples/example_30_2.py'),
    '31-1': ('Compare an illustrative planner path with a local reflex budget', [('examples/example_31_1.py', None)], 'examples/example_31_1.py'),
    '31-2': ('Keep a local reflex independent of the planner', [('awsm/reflex.py', None), ('examples/example_31_2.py', None)], 'examples/example_31_2.py'),
})


def region(path: str, name: str | None) -> str:
    text = (ROOT / path).read_text(encoding="utf-8")
    if name is None:
        if path.endswith(".py"):
            text = re.sub(r'\A""".*?"""\n+', "", text, flags=re.S)  # drop module docstring
        else:
            text = re.sub(r"\A(//|/\*).*?\n+", "", text)            # drop header comment
        lines = text.splitlines()
    else:
        match = re.search(rf"# --8<-- \[start:{name}\]\n(.*?)# --8<-- \[end:{name}\]", text, re.S)
        if not match:
            raise KeyError(f"{path}: no region {name!r}")
        lines = match.group(1).splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def run(command: str) -> str:
    env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONIOENCODING="utf-8")
    done = subprocess.run([sys.executable, *command.split()], cwd=ROOT, env=env,
                          capture_output=True, text=True, timeout=120, check=True)
    return done.stdout.rstrip()


def build() -> dict:
    listings = {}
    for book_id, (caption, parts, command) in LISTINGS.items():
        chunks = []
        for path, name in parts:
            body = region(path, name)
            if len(parts) > 1 and (not chunks or chunks[-1][0] != path):
                body = f"# {path}\n{body}" if path.endswith(".py") else body
            chunks.append((path, body))
        code = "\n\n\n".join(body for _, body in chunks)
        output = None
        if command:
            output = f"$ python {command}\n{run(command)}"
        listings[book_id] = {"caption": f"Example {book_id}. {caption}",
                             "code": code, "output": output,
                             "files": sorted({p for p, _ in parts})}
    return listings


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "listings.json"
    data = build()
    Path(target).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = sum(item["code"].count("\n") + 1 for item in data.values())
    print(f"{len(data)} listings, {lines} code lines -> {target}")
