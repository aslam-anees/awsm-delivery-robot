from awsm.uncertainty import choose_threshold, risk_coverage

# (confidence, was the label read correctly?) from a held-out night shift
validation = [(0.97, True), (0.95, True), (0.93, True), (0.91, False),
              (0.88, True), (0.84, True), (0.79, False), (0.74, True),
              (0.66, False), (0.52, False)]
for t in (0.5, 0.7, 0.8, 0.9):
    coverage, risk = risk_coverage(validation, t)
    print(f"threshold {t:.1f}: coverage {coverage:.1f}, selective risk {risk:.3f}")
print("lowest threshold with risk <= 0.20:",
      choose_threshold(validation, 0.20, (0.5, 0.7, 0.8, 0.9)))
