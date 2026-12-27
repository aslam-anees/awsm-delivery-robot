from awsm.uncertainty import consensus

for predictions in [("tote", "tote"), ("tote", "bin"), ("unknown", "tote")]:
    status, label = consensus(predictions)
    print(predictions, status, f"use {label}" if label else "pause and inspect")
