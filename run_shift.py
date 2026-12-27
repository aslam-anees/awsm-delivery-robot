"""Run one simulated night shift of awsm deliveries and print the shift report.

    python run_shift.py                 # 200 trips, seed 7
    python run_shift.py --trips 500 --seed 11 --trace runs/shift.jsonl
"""

import argparse
import os
from collections import Counter

from awsm.economics import cost_per_useful_delivery
from awsm.evaluation import by_stratum, wilson_interval
from awsm.exposure import rate_report
from awsm.mission import Shift, deliver, make_planner
from awsm.sim import FloorWorld

ASSIST_MINUTES = {"label_scanned_by_hand": 1.5, "pick_assisted": 3.0,
                  "floor_cleared_by_staff": 6.0, "placement_confirmed_by_hand": 2.0,
                  "permit_reissued": 0.5, "motion_denied": 5.0}


def run(trips: int, seed: int) -> tuple[list, Shift]:
    events: list = []
    shift = Shift(planner=make_planner(events))
    world = FloorWorld(seed)
    results = []
    for i in range(trips):
        shift.window_salt = f"w-{i // 20:03d}"     # rotate the BLE salt
        results.append(deliver(world.trip(i), shift))
        if i % 10 == 9:
            shift.planner.probe(healthy=True, task_id=f"probe-{i}")
    return results, shift


def report(results: list, shift: Shift) -> None:
    status = Counter(r.status for r in results)
    useful = status["delivered"] + status["delivered_with_assist"]
    assists = Counter(a for r in results for a in r.assists)
    km = sum(r.distance_m for r in results) / 1000
    print(f"trips {len(results)}  delivered {status['delivered']}  "
          f"with assist {status['delivered_with_assist']}  refused {status['refused']}")
    for name, count in sorted(assists.items()):
        print(f"  assist {name:28s} {count:3d}")
    assisted = status["delivered_with_assist"]
    low, high = wilson_interval(assisted, useful)
    print(f"assisted share {assisted / useful:.3f}  (95% Wilson {low:.3f}-{high:.3f})")
    print("by corridor:")
    rows = [{"corridor": r.corridor, "assists": len(r.assists)}
            for r in results if r.status != "refused"]
    for corridor, row in by_stratum(rows, "corridor").items():
        print(f"  {corridor}: {row['assists']}/{row['trials']} assisted, "
              f"95% Wilson {row['wilson_95'][0]:.3f}-{row['wilson_95'][1]:.3f}")
    rate = rate_report(sum(assists.values()), useful, "deliveries", 1000,
                       period="sim shift", source="run_shift.py")
    print("assists:", rate["rate"], f"over {km:.1f} km driven")
    minutes = sum(ASSIST_MINUTES[a] * n for a, n in assists.items())
    cost = cost_per_useful_delivery(
        {"hardware_amortized": 95.0, "support": 30.0, "energy": 4.0},
        useful, minutes, labor_per_minute=0.75)
    print(f"cost per useful delivery {cost['per_useful_delivery']:.2f} "
          f"(assist labor {cost['assist_cost']:.2f} of {cost['total']:.2f})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trips", type=int, default=200)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--trace", default=None, help="write a JSONL trace here")
    args = parser.parse_args()
    results, shift = run(args.trips, args.seed)
    report(results, shift)
    if args.trace:
        os.makedirs(os.path.dirname(args.trace) or ".", exist_ok=True)
        shift.trace.dump(args.trace)
        print(f"trace: {len(shift.trace.events)} events -> {args.trace}")


if __name__ == "__main__":
    main()
