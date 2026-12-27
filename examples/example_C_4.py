from awsm.patterns import GainCandidate, GainLimits, publish_gain

limits = GainLimits(min_gain=0.2, max_gain=0.8, qualified_gain=0.45,
                    minimum_samples=200, minimum_success=0.97)
log = []
accepts = lambda gain: gain <= 0.7
for candidate in [GainCandidate(0.95, "g-7", 400, 0.99),
                  GainCandidate(0.60, "g-8", 120, 0.99),
                  GainCandidate(0.60, "g-9", 400, 0.95),
                  GainCandidate(0.60, "g-10", 400, 0.99)]:
    print(candidate.version, publish_gain(candidate, limits, accepts, log))
print(log)
