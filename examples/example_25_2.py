from awsm.hardware import parts

for part in parts:
    print(f"{part.name} | {part.interface} | {part.rate_hz} Hz | "
          f"{part.failure_mode} | {part.log_field}")

power_allowance_w = {"compute_logic": 18, "sensors": 8, "base": 34, "arm": 10}
print(f"all-on allowance: {sum(power_allowance_w.values())} W")
