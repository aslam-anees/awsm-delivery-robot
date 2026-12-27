"""awsm: delivery robot, as a runnable teaching project.

Each module corresponds to one chapter of *Physical AI: The Duality of Agentic
and Robotic Autonomy*. The modules are small on purpose: every function is a
decision the robot makes, and every decision can be tested without hardware.

    mission      the whole delivery loop (Chapter 1)
    evidence     observation vs. inference vs. verification (Chapter 1)
    autonomy     scoped, expiring permits (Chapter 2)
    cadence      inference cadence, latest-frame slot, action chunks (Chapter 3)
    odd          operating-domain gate (Chapter 4)
    sensors      sensor eligibility, time pairing, filters (Chapter 5)
    labels       bay-label parser with a model fallback (Chapter 5)
    ble          RSSI summaries, hysteresis, private occupancy (Chapter 6)
    perception   calibration, workspace bounds, state age, pose (Chapter 7)
    uncertainty  abstention, disagreement, coverage (Chapter 8)
    episodes     demonstrations, group splits, label history (Chapters 9-10)
    sim          floor world and parameter sweeps (Chapter 11)
    compile      discover with a model, compile to a rule (Chapter 12)
    control      recovery states, envelopes, measured outcomes (Chapter 13)
    skills       skill contracts and a resumable ledger (Chapter 14)
    compute      latency budgets, idempotent batches, fallbacks (Chapter 15)
    navigation   route graph, dead reckoning, fiducials (Chapter 16)
    trace        provenance events, correlation, replay (Chapter 17)
    evaluation   rule of three, Wilson intervals, strata (Chapter 18)
    safety       an independent stop path (Chapter 19)
    fleet        canaries and A/B slot activation (Chapter 20)
    agent_policy tool gates for coding agents (Chapter 21)
    exposure     rates that keep their denominators (Chapter 22)
    scope        accept a task only inside tested scope (Chapter 23)
    economics    cost per useful delivery (Chapter 24)
    patterns     reusable patterns from Appendix C
"""

__version__ = "1.0.0"
ROBOT_ID = "awsm-03"
