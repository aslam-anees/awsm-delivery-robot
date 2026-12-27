from awsm.perception import update_pose

print(update_pose(2.1, 0.16, measurement=2.0, sensor_variance=0.09))
print(update_pose(2.1, 0.16, measurement=2.9, sensor_variance=0.09))
