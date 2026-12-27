from awsm.compile import disagreements

model = lambda x: x >= 0.50      # what the learned detector does
rule = lambda x: x >= 0.52       # the compiled rule we want to ship
holdout = [0.10, 0.40, 0.505, 0.51, 0.55, 0.90]
print(disagreements(model, rule, holdout))
