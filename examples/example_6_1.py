from awsm.ble import summarize_rssi

for window in ([-67, -66, -92, -68, -65], [-64, -66, -65, -63, -65]):
    summary = summarize_rssi(window)
    stable = summary is not None and summary["spread_db"] <= 10
    print(summary, "stable" if stable else "unstable: do not infer a zone")
