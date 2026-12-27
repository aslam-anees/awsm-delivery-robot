# Chapter 20 · The release that boots and still fails

Run these commands in the **awsm-delivery-robot** directory. Docker needs a local
engine and the Python base image. The first build may fetch that image.

```sh
docker build -t awsm-probe:42 .
docker run --rm --network none --read-only awsm-probe:42
docker run --rm --network none --read-only awsm-probe:42 --max-age-ms 150
```

You can run the same Python entry point without Docker.

```sh
python -m rollout
python -m rollout --max-age-ms 150
```

Each run starts a fresh simulated robot with release 41 active in slot A.
The candidate for slot B uses the same decision function as awsm. Its input
comes from the two motion records for task t-0057 in the seed-7 shift.
Those records stay fixed while you change the candidate’s freshness limit.

| Frame age | Recorded at 100 ms | Candidate at 150 ms |
| --- | --- | --- |
| 140 ms | refresh | continue |
| 20 ms | continue | continue |

At 100 ms both decisions match. The simulation activates B and evaluates
48 invented robot-hours with zero critical events and 0.07 assists per
delivery against a 0.06 baseline. It prints `propose_next_cohort`.
A person still decides whether to expand.

The 150 ms run deliberately exits with status 1. A frame awsm once rejected
now qualifies for motion. The last two lines are `kept:rel-41` and
`rollback:task_probe`. A stays active. Try 139 and 140 to find the boundary.

## What the container demonstrates

Docker builds a reusable image from Python, the replay code and two
simulated records. Each run starts a process as user 10001, with a read-only
root filesystem and no external network. The process keeps its two slots in
memory. Removing the container discards that state. No device is attached.

This is a regression check, not an OTA installer. The release labels are
illustrative. Signature and boot success are simulated. A real release needs
a trusted manifest, an immutable image digest for the target architecture,
compatibility checks and independently collected fleet evidence. The tag
`awsm-probe:42` is a local convenience and can be reassigned.
