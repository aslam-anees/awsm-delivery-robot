from awsm.perception import Calibration, camera_to_base

cal = Calibration(version="wrist-4", matrix=(1.0, 0.0, 0.05, 0.0, 1.0, -0.02))
print(camera_to_base((0.40, 0.20), cal, mount_version="wrist-4"))
print(camera_to_base((0.40, 0.20), cal, mount_version="wrist-5"))
