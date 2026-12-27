from awsm.buses import BusWindow, assess

windows = {
    "clean": BusWindow(1000, 3, False, 28),
    "retry burst": BusWindow(1000, 25, False, 40),
    "stale sample": BusWindow(1000, 2, False, 312),
    "bus off": BusWindow(1000, 1, True, 20),
}
for name, window in windows.items():
    print(f"{name}: {assess(window)}")
