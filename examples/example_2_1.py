from awsm.autonomy import Permit, check_permit

permit = Permit(task_id="t-0042", operation="deliver",
                resources=frozenset({"N2"}), expires_at_ms=600_000,
                issuer="fleet-server")
requests = [
    ("deliver", "N2", 120_000),
    ("deliver", "N4", 120_000),
    ("open_door", "N2", 120_000),
    ("deliver", "N2", 600_000),
]
for operation, bay, now_ms in requests:
    ok, reason = check_permit(permit, task_id="t-0042", operation=operation,
                              resource=bay, now_ms=now_ms)
    print(f"{operation:9s} {bay} at {now_ms:>7} ms -> {reason}")
