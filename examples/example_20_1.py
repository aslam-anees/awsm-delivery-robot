from awsm.fleet import rollout_decision

baseline = 0.08                               # assists per delivery, prior release
for hours, critical, assist_rate in [(12, 0, 0.07), (48, 1, 0.06),
                                     (48, 0, 0.14), (48, 0, 0.07)]:
    print(f"{hours:3d} h, {critical} critical, assist {assist_rate:.2f} ->",
          rollout_decision(hours, critical, assist_rate, baseline))
