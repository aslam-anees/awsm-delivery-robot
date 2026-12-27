from awsm.sensors import nearest_pair

wrist_camera = [(1000, "gripper closed"), (1100, "tote lifted")]
load_cell = [(1008, "contact"), (1240, "load +2.4 kg")]
print(nearest_pair(wrist_camera, load_cell, tolerance_ms=20))
