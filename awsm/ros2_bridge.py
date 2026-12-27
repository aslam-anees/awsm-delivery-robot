import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile
from rclpy.qos import ReliabilityPolicy
from sensor_msgs.msg import Image
from std_msgs.msg import Float32

MAX_AGE_NS = 100_000_000


class FrameAgeNode(Node):
    def __init__(self):
        super().__init__("awsm_frame_age")
        sensor_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
        )
        self.age_pub = self.create_publisher(
            Float32, "/wrist_camera/frame_age_seconds", 1
        )
        self.create_subscription(
            Image, "/wrist_camera/image", self.on_image, sensor_qos
        )
        self.last_usable_stamp_ns = None

    def on_image(self, image):
        stamp_ns = image.header.stamp.sec * 1_000_000_000
        stamp_ns += image.header.stamp.nanosec
        if stamp_ns <= 0:
            self.get_logger().warning("refusing missing frame timestamp")
            return
        age_ns = self.get_clock().now().nanoseconds - stamp_ns
        if age_ns < 0 or age_ns > MAX_AGE_NS:
            self.get_logger().warning(f"refusing frame age_ns={age_ns}")
            return
        self.last_usable_stamp_ns = stamp_ns
        age = Float32()
        age.data = age_ns / 1_000_000_000
        self.age_pub.publish(age)


def main():
    rclpy.init()
    node = FrameAgeNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
