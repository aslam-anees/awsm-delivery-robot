from awsm.odd import OperatingDomain, evaluate_domain

domain = OperatingDomain()
ok = {"mapped_route": True, "lighting_ok": True, "local_stop_ready": True}
trips = [
    ("N2 via C1", ["C1"], "N2", 3.2, ok),
    ("N3 via elevator", ["C2", "freight_elevator"], "N3", 2.0, ok),
    ("N1 heavy, lights out", ["C1"], "N1", 9.5, {**ok, "lighting_ok": False}),
]
for name, route, bay, kg, conditions in trips:
    inside, reasons = evaluate_domain(domain, route, bay, kg, conditions)
    print(f"{name:22s} {'go' if inside else 'hold'} {reasons}")
