from awsm.sensors import Kalman1D

kf = Kalman1D(dt=0.1)
for z in [0.12, 0.19, 0.17, 0.31, 0.36]:     # noisy position fixes, metres
    position, velocity = kf.step(z)
    print(f"z={z:.2f}  position={position:.3f}  velocity={velocity:.3f}")
