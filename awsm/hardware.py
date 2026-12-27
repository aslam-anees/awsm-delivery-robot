from dataclasses import dataclass


@dataclass(frozen=True)
class HardwarePart:
    name: str
    interface: str
    rate_hz: int
    failure_mode: str
    log_field: str


parts = (
    HardwarePart("base encoders", "CAN", 1000, "no count update", "wheel_counts"),
    HardwarePart("front depth camera", "USB 3", 30, "stale frame",
                 "depth_frame_age_ms"),
    HardwarePart("safety scanner", "safety I/O", 20, "fault state",
                 "scanner_zone_state"),
    HardwarePart("MCU", "PWM/CAN", 1000, "watchdog reset", "watchdog_resets"),
    HardwarePart("BMS", "CAN", 1, "stale pack reading", "pack_voltage_v"),
)

