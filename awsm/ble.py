"""Chapter 6: BLE as evidence.

awsm listens for site-issued BLE badges at the worker-aisle crossing. RSSI
is evidence of proximity, never a position, and never a safety function: the
laser scanner and bumper protect people. BLE lets awsm *plan* (yield early,
slow down) instead of only reacting.

Phones randomize their advertising addresses, so awsm does not count phones.
It counts site-issued badges, and even those are reduced to per-window tokens
at the scanner so that no raw identifier reaches the fleet server.
"""

import hashlib
from dataclasses import dataclass
from statistics import median


# --8<-- [start:summary]
def summarize_rssi(samples: list[float | None], low: float = -100.0,
                   high: float = -20.0, min_count: int = 3) -> dict | None:
    values = [s for s in samples if s is not None and low <= s <= high]
    if len(values) < min_count:
        return None
    return {"count": len(values), "median_dbm": median(values),
            "spread_db": max(values) - min(values)}
# --8<-- [end:summary]


# --8<-- [start:hysteresis]
def update_zone(previous: str, rssi_dbm: float, enter_at: float = -62.0,
                exit_at: float = -72.0) -> str:
    if previous == "inside" and rssi_dbm < exit_at:
        return "outside"
    if previous == "outside" and rssi_dbm >= enter_at:
        return "inside"
    return previous
# --8<-- [end:hysteresis]


# --8<-- [start:debouncer]
@dataclass
class ZoneDebouncer:
    enter_dbm: float = -66.0
    exit_dbm: float = -74.0
    enter_dwell_s: float = 1.5
    exit_dwell_s: float = 3.0
    max_age_s: float = 5.0
    state: str = "unknown"
    candidate: str | None = None
    candidate_since: float | None = None
    observed_at: float | None = None

    def update(self, now_s: float, rssi_dbm: float | None) -> str:
        if rssi_dbm is None:
            return self._expire(now_s)
        self.observed_at = now_s
        if rssi_dbm >= self.enter_dbm:
            return self._candidate("inside", now_s, self.enter_dwell_s)
        if rssi_dbm <= self.exit_dbm:
            return self._candidate("outside", now_s, self.exit_dwell_s)
        self.candidate = None
        self.candidate_since = None
        return self._expire(now_s)

    def _candidate(self, target: str, now_s: float, dwell_s: float) -> str:
        if self.candidate != target:
            self.candidate = target
            self.candidate_since = now_s
        elif now_s - self.candidate_since >= dwell_s:
            self.state = target
            self.candidate = None
            self.candidate_since = None
        return self.state

    def _expire(self, now_s: float) -> str:
        if self.observed_at is None or now_s - self.observed_at > self.max_age_s:
            self.state = "unknown"
            self.candidate = None
            self.candidate_since = None
        return self.state
# --8<-- [end:debouncer]


# --8<-- [start:aggregate]
def aggregate_zone_events(events: list[tuple[str, str, str]]) -> dict:
    """Reduce (badge_id, zone, transition) events to counts; drop the IDs."""
    report: dict[str, int] = {}
    for _badge_id, zone, transition in events:
        key = f"{zone}:{transition}"
        report[key] = report.get(key, 0) + 1
    return dict(sorted(report.items()))
# --8<-- [end:aggregate]


# --8<-- [start:occupancy]
def window_token(badge_id: str, window_salt: str) -> str:
    """Group reports within a window. A predictable salt and a short hash
    do not guarantee anonymity or prevent linkage."""
    return hashlib.sha256(f"{window_salt}:{badge_id}".encode()).hexdigest()[:8]


@dataclass(frozen=True)
class ZoneReport:
    receiver: str
    token: str
    state: str       # "inside", "outside", or "unknown"
    age_s: float     # seconds since this receiver last heard the badge


def crossing_occupancy(reports: list[ZoneReport], stale_after_s: float) -> dict:
    fresh = [r for r in reports if 0 <= r.age_s <= stale_after_s]
    present = {r.token for r in fresh if r.state == "inside"}
    partial = (not fresh or len(fresh) != len(reports) or
               any(r.state not in {"inside", "outside"} for r in fresh))
    return {"badges_inside": len(present),
            "confidence": "partial" if partial else "bounded"}


def crossing_action(occupancy: dict) -> str:
    if occupancy["badges_inside"] > 0:
        return "yield_at_crossing"
    if occupancy["confidence"] == "partial":
        return "creep_and_rely_on_scanner"
    return "proceed_at_crossing_speed"
# --8<-- [end:occupancy]
