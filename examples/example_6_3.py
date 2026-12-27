from awsm.ble import aggregate_zone_events

events = [("badge-17", "crossing", "enter"), ("badge-17", "crossing", "exit"),
          ("badge-04", "crossing", "enter"), ("badge-22", "bench", "enter"),
          ("badge-04", "crossing", "exit")]
print(aggregate_zone_events(events))
