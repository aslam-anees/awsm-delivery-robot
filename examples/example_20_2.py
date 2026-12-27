from awsm.fleet import Device, config_drift

device = Device()
print(device.activate("rel-42", signature_ok=True, boots=True, task_probe_ok=False))
print(device.activate("rel-42", signature_ok=True, boots=True, task_probe_ok=True))
print(device.log)
print(config_drift({"model": "rel-42", "max_speed_mps": 1.0},
                   {"model": "rel-42", "max_speed_mps": 1.2}))
