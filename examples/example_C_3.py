from awsm.patterns import MotionResult, planar_tracking_error

result = MotionResult(requested_x_m=18.0, requested_y_m=0.0, measured_x_m=17.97,
                      measured_y_m=0.04, source_time_ns=163_000_000_000,
                      controller_status="goal_reached")
print(planar_tracking_error(result))
