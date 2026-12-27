"""Chapter 1 (and every chapter after it): the whole delivery loop.

`deliver` takes one trip from the packing bench to a bay and returns a result
that says not only *whether* the tote arrived, but what evidence showed it and
which people had to help. Each step calls the module from the chapter that
explains it, so the loop doubles as a map of the book.
"""

from dataclasses import dataclass, field

from awsm import ROBOT_ID, __version__
from awsm.autonomy import Permit, check_permit
from awsm.ble import ZoneReport, crossing_action, crossing_occupancy, window_token
from awsm.cadence import Frame
from awsm.clock import SimClock
from awsm.compute import PlannerCall
from awsm.control import advance, check_command
from awsm.labels import LabelContext, route_label
from awsm.navigation import DeadReckoning, route_to
from awsm.odd import OperatingDomain, evaluate_domain
from awsm.safety import SafetyState, authorize_motion
from awsm.sim import Trip, slip_proxy, speed_limit_mps
from awsm.skills import TaskLedger
from awsm.trace import TraceLog, motion_decision

CORRIDOR_SPEED_MPS = 1.0
CROSSING_SPEED_MPS = 0.5
DOCK_TOLERANCE_M = 0.05


# --8<-- [start:control_cycle]
def control_cycle(get_frame, plan, allows, execute, verify, clock: SimClock, *,
                  max_retries: int = 2, max_age_ms: int = 100,
                  backoff_ms: int = 50) -> tuple[bool, str]:
    """One supervised motion: fresh evidence in, verified effect out."""
    for attempt in range(max_retries + 1):
        frame = get_frame()
        if frame is None:
            return False, "no_observation"
        age_ms = clock.now_ms() - frame.captured_ms
        if age_ms < 0 or age_ms > max_age_ms:
            return False, "stale_or_invalid_timestamp"
        try:
            proposal = plan(frame)
        except TimeoutError:
            clock.advance(backoff_ms * (attempt + 1))   # bounded backoff
            continue                                    # re-observe, re-plan
        if not allows(proposal, frame):
            return False, "validator_rejected"
        execute(proposal, expires_ms=frame.captured_ms + max_age_ms)
        if verify(proposal):
            return True, "verified"
        return False, "effect_not_verified"             # never retry blindly
    return False, "retries_exhausted"
# --8<-- [end:control_cycle]


@dataclass
class DeliveryResult:
    task_id: str
    bay: str
    corridor: str
    status: str                 # delivered, delivered_with_assist, refused
    assists: list = field(default_factory=list)
    distance_m: float = 0.0
    duration_ms: int = 0


@dataclass
class Shift:
    clock: SimClock = field(default_factory=SimClock)
    trace: TraceLog = field(default_factory=TraceLog)
    domain: OperatingDomain = field(default_factory=OperatingDomain)
    ledger: TaskLedger = field(default_factory=TaskLedger)
    planner: PlannerCall | None = None
    window_salt: str = "w-000"


def _sim_reader(text: str) -> str | None:
    """Stand-in for an OCR / vision-language reader: fixes smudges, not tears."""
    cleaned = text.upper().replace(" ", "-")
    return cleaned if cleaned.count("-") == 3 else None


# --8<-- [start:deliver]
def deliver(trip: Trip, shift: Shift) -> DeliveryResult:
    clock, task = shift.clock, trip.task_id
    start_ms = clock.now_ms()

    def log(kind: str, component: str = "mission", **payload) -> None:
        shift.trace.write(task, ROBOT_ID, clock.now_ms(), component,
                          __version__, kind, payload)

    corridor, waypoints = route_to(trip.bay)
    result = DeliveryResult(task, trip.bay, corridor, "refused")

    # Chapter 4: is this trip inside the operating domain at all?
    inside, reasons = evaluate_domain(
        shift.domain, list(trip.route), trip.bay, trip.payload_kg,
        {"mapped_route": True, "lighting_ok": True, "local_stop_ready": True})
    if not inside:
        log("refused", "odd", reasons=reasons)
        return result

    # Chapter 2: authority is scoped to this task, this bay, and ten minutes.
    permit = Permit(task, "deliver", frozenset({trip.bay}),
                    start_ms + 600_000, "fleet-server")

    # Chapters 5 and 8: parse the label; the reader only sees the leftovers.
    label = route_label(trip.label_text, LabelContext(
        frozenset(shift.domain.bays), task_tote=trip.tote), _sim_reader)
    log("label", "labels", status=label["status"],
        source=label.get("source", "none"))
    if label["status"] != "accept":
        result.assists.append("label_scanned_by_hand")

    # Chapters 1, 3, and 17: act only on fresh evidence, and record why.
    age_ms = 140 if trip.stale_first_frame else 40
    inputs = {"age_ms": age_ms, "max_age_ms": 100,
              "confidence": 0.93, "min_confidence": 0.8}
    decision = motion_decision(inputs)
    log("motion_decision", decision=decision, inputs=inputs)
    if decision == "refresh":
        clock.advance(33)                       # capture one new frame
        inputs = {**inputs, "age_ms": 20}
        log("motion_decision", decision=motion_decision(inputs), inputs=inputs)

    # Chapter 13: the pick advances only on a measured load-cell change.
    for attempt in range(1, 3):
        clock.advance(4_000)
        held = attempt > trip.grasp_slips
        log("pick", "control", attempt=attempt,
            verdict=advance("pick", {"load_cell_delta_ok": held}))
        if held:
            break
    else:
        result.assists.append("pick_assisted")
    shift.ledger.record(task, "tote_held", f"ev-{task}-pick")

    # Chapter 15: plan the route; the breaker falls back to the edge planner.
    source, _ = shift.planner.plan({"task_id": task, "bay": trip.bay,
                                    "timeouts": trip.planner_timeouts})
    log("plan", "compute", source=source)

    # Chapters 6, 11, 13, 16, 19: drive the legs.
    nav = DeadReckoning()
    safety = SafetyState(False, "clear", CORRIDOR_SPEED_MPS, task)
    slip = slip_proxy(trip.surface, trip.payload_kg)
    for (name_a, xa, ya), (name_b, xb, yb) in zip(waypoints, waypoints[1:]):
        limit = speed_limit_mps(slip, CORRIDOR_SPEED_MPS)
        if limit == 0.0:
            log("floor_hold", "sim", surface=trip.surface, slip=slip)
            result.assists.append("floor_cleared_by_staff")
            clock.advance(120_000)
            slip = slip_proxy("clean", trip.payload_kg)   # staff cleared the spill
            limit = speed_limit_mps(slip, CORRIDOR_SPEED_MPS)
        if name_b == "crossing":
            token = window_token("badge-17", shift.window_salt)
            zone = "inside" if trip.worker_at_crossing else "outside"
            reports = [ZoneReport("rx-west", token, zone, 0.6)]
            action = crossing_action(crossing_occupancy(reports, stale_after_s=3.0))
            log("crossing", "ble", action=action)
            if action == "yield_at_crossing":
                clock.advance(4_000)
            elif action == "creep_and_rely_on_scanner":
                # Illustrative degraded speed, not a protective function.
                limit = min(limit, 0.1)
            limit = min(limit, CROSSING_SPEED_MPS)
        ok, why = authorize_motion({"speed_mps": limit, "task_id": task}, safety)
        accepted, why_env = check_command(
            limit, 100, max_speed_mps=CORRIDOR_SPEED_MPS,
            max_duration_ms=150)
        if not (ok and accepted):
            log("motion_denied", "safety", reason=why if not ok else why_env)
            result.assists.append("motion_denied")
            return result
        dx, dy = xb - xa, yb - ya
        distance = (dx * dx + dy * dy) ** 0.5
        heading = 0.0 if dx else 1.5707963267948966
        nav.step(limit, heading, distance / limit)
        clock.advance(int(1000 * distance / limit))
        result.distance_m += distance
    nav.fiducial_fix(*waypoints[-1][1:])        # bay marker resets the estimate
    log("arrived", "navigation", sigma_m=nav.sigma_m,
        may_dock=nav.may_dock(DOCK_TOLERANCE_M))

    # Chapters 2 and 13: still authorized? Then place and verify.
    allowed, why = check_permit(permit, task_id=task, operation="deliver",
                                resource=trip.bay, now_ms=clock.now_ms())
    if not allowed:
        log("permit_denied", "autonomy", reason=why)
        result.assists.append("permit_reissued")
    clock.advance(3_000)
    verdict = advance("place", {"tote_at_destination": trip.placement_confirmed})
    log("place", "control", verdict=verdict)
    if verdict != "advance":
        result.assists.append("placement_confirmed_by_hand")
    shift.ledger.record(task, "tote_placed", f"ev-{task}-place")

    result.status = "delivered_with_assist" if result.assists else "delivered"
    result.duration_ms = clock.now_ms() - start_ms
    log("done", status=result.status, assists=result.assists)
    return result
# --8<-- [end:deliver]


def make_planner(events: list) -> PlannerCall:
    """A remote planner that times out as often as the trip says it does."""
    budget: dict[str, int] = {}

    def remote(request: dict) -> str:
        used = budget.get(request["task_id"], 0)
        if used < request["timeouts"]:
            budget[request["task_id"]] = used + 1
            raise TimeoutError("fleet planner did not answer in time")
        return f"route:{request['bay']}"

    def edge(request: dict) -> str:
        return f"edge-route:{request['bay']}"

    return PlannerCall(remote, edge, events, max_failures=3)


def frame_at(clock: SimClock, sequence: int, age_ms: int = 0) -> Frame:
    return Frame(sequence, clock.now_ms() - age_ms)
