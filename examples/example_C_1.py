from awsm.ble import ZoneDebouncer

zone = ZoneDebouncer()
for t, rssi in [(0.0, -70), (0.5, -64), (1.0, -63), (2.0, -62), (2.5, -80),
                (3.0, -79), (6.5, -78), (8.0, None), (12.0, None)]:
    print(f"t={t:4.1f}s rssi={rssi!s:>4s} -> {zone.update(t, rssi)}")
