"""Replay every recorded motion decision for one task and check it still holds.

    python run_shift.py --trace runs/shift.jsonl
    python replay.py runs/shift.jsonl t-0042
"""

import sys

from awsm.trace import TraceLog, correlate, replay


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    events = TraceLog.load(sys.argv[1])
    task_id = sys.argv[2]
    timeline = correlate(events, task_id)
    if not timeline:
        print(f"no events for {task_id}")
        return 1
    for e in timeline:
        print(f"{e.t_ms:>9} ms  {e.component:10s} {e.kind:16s} {e.payload}")
    checks = replay(events, task_id)
    for recorded, again, same in checks:
        print(f"replay: recorded={recorded} now={again} {'OK' if same else 'CHANGED'}")
    return 0 if all(same for *_, same in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
