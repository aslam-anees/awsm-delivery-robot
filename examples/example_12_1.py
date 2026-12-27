from awsm.compile import sweep_boundary

# (motion score, did the scene really change?) labelled from replays
rows = [(0.12, False), (0.21, False), (0.38, False), (0.44, True),
        (0.47, False), (0.58, True), (0.72, True), (0.86, True)]
print("threshold  accuracy  false_accept  false_reject")
for t, acc, fa, fr in sweep_boundary(rows, (0.3, 0.4, 0.5, 0.6)):
    print(f"{t:9.1f}  {acc:8.3f}  {fa:12d}  {fr:12d}")
