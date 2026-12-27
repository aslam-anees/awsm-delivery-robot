from awsm.perception import within_workspace

tray_reach = [(-0.5, 0.8), (-0.6, 0.6), (0.0, 1.2)]     # x, y, z in metres
for pose in [(0.3, 0.1, 0.5), (0.9, 0.1, 0.5)]:
    verdict = "eligible for planner" if within_workspace(pose, tray_reach) \
        else "outside reach; request another view"
    print(pose, verdict)
