from awsm.scope import within_tested_scope

household = {"room": {"laundry"}, "fixture": {"washer-a"},
             "path": {"clear"}, "supervisor": {"present"}}
print(within_tested_scope({"room": "laundry", "fixture": "washer-a",
                           "path": "cluttered", "supervisor": "present"}, household))
awsm = {"route": {"C1", "C2"}, "shift": {"night"}, "payload": {"tote", "white mug"}}
print(within_tested_scope({"route": "freight_elevator", "shift": "night",
                           "payload": "tote"}, awsm))
