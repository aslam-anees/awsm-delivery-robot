from awsm.evaluation import rule_of_three, wilson_interval

for failures, trials in [(0, 20), (0, 100), (0, 1000), (3, 200)]:
    low, high = wilson_interval(failures, trials)
    r3 = f"{rule_of_three(trials):.4f}" if failures == 0 else "  n/a "
    print(f"{failures}/{trials:<5d} rule of three {r3}   "
          f"Wilson 95% {low:.4f}-{high:.4f}")
