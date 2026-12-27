from awsm.reflex import tote_drop_reflex

for sample in [(True, 0.4), (True, 4.2), (False, 0.0)]:
    event = tote_drop_reflex(*sample)
    print(event.reason, event.stop_output)
