from awsm.uncertainty import OperatingPoint, break_even_threshold, decide

# A person checking a pick costs $1.50; delivering the wrong tote costs $30.
threshold = round(break_even_threshold(review_cost=1.50, error_cost=30.00), 3)
point = OperatingPoint(threshold=threshold, owner="perception release review",
                       version="op-2026-11")
for score in (0.97, 0.93, 0.42):
    print(score, decide(score, point))
print("threshold", point.threshold, "owned by", point.owner, point.version)
