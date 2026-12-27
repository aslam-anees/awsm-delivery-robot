from awsm.ble import (ZoneReport, crossing_action, crossing_occupancy,
                      window_token)

salt = "w-118"                       # illustrative window identifier
t17, t04 = window_token("badge-17", salt), window_token("badge-04", salt)
reports = [
    ZoneReport("rx-west", t17, "inside", 0.8),
    ZoneReport("rx-east", t17, "inside", 1.9),   # same badge, second receiver
    ZoneReport("rx-east", t04, "inside", 7.0),   # stale: does not count
]
occupancy = crossing_occupancy(reports, stale_after_s=3.0)
print(occupancy, "->", crossing_action(occupancy))

reports = [ZoneReport("rx-west", t04, "unknown", 0.4)]
occupancy = crossing_occupancy(reports, stale_after_s=3.0)
print(occupancy, "->", crossing_action(occupancy))
