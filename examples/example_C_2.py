from awsm.patterns import PoseEvidence, accept_pose

ev = PoseEvidence(1.20, 0.35, "map", observed_at_ns=1_000_000_000,
                  source_id="fiducial-N2", quality=0.92)
checks = dict(max_age_ns=200_000_000, required_frame="map", min_quality=0.8)
print(accept_pose(ev, now_ns=1_100_000_000, **checks))
print(accept_pose(ev, now_ns=1_300_000_000, **checks))
print(accept_pose(ev, now_ns=1_100_000_000, **{**checks, "required_frame": "odom"}))
