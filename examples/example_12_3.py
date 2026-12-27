from awsm.compile import CadenceTuner, MeanBandit

log = []
tuner = CadenceTuner(MeanBandit(), allowed=lambda stride: stride in (1, 2, 3, 4),
                     log=log)
# measured success rate and normalized compute cost for each qualified stride
measured = {1: (0.99, 0.30), 2: (0.98, 0.15), 3: (0.97, 0.10), 4: (0.96, 0.06)}
for _ in range(6):
    stride = tuner.choose(sensors_fresh=True)
    tuner.observe(stride, *measured[stride])
print("selected stride after six shifts:", tuner.current)
tuner.observe(4, success_rate=0.91, cost=0.06)      # a bad night on stride 4
print("after the success gate failed:", tuner.current, "enabled:", tuner.enabled)
print("next choice:", tuner.choose(sensors_fresh=True))
for entry in log:
    print(entry)
