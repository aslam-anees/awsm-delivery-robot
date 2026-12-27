"""Rehearse a candidate release against two recorded decisions from Chapter 17."""
import argparse
from pathlib import Path

from awsm.fleet import Device, rollout_decision
from awsm.trace import TraceLog, motion_decision


def task_probe(events, max_age_ms):
    # An empty trace would otherwise pass a loop that found no mismatches.
    ages = [e.payload["inputs"]["age_ms"] for e in events
            if e.task_id == "t-0057" and e.kind == "motion_decision"]
    if len(events) != 2 or ages != [140, 20]:
        print("incomplete or unexpected probe")
        return False

    matched = True
    for event in events:
        inputs = event.payload["inputs"]
        recorded = event.payload["decision"]
        candidate = motion_decision({**inputs, "max_age_ms": max_age_ms})
        print(f"{inputs['age_ms']} ms  recorded={recorded}  candidate={candidate}")
        if candidate != recorded:
            matched = False
    return matched


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-age-ms", type=int, default=100)
    args = parser.parse_args()
    events = TraceLog.load(Path(__file__).with_name("t-0057.jsonl"))
    robot = Device()
    # In this simulation the candidate has already passed signature and boot checks.
    passed = task_probe(events, args.max_age_ms)
    print(robot.activate("rel-42", signature_ok=True, boots=True, task_probe_ok=passed))
    if not passed:
        print("rollback:" + robot.log[-1][1])
        return 1

    # Simulated cohort evidence. A proposal still needs an operator's approval.
    print(rollout_decision(robot_hours=48, critical_events=0,
                           assist_rate=0.07, baseline_assist_rate=0.06))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
