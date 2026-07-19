#!/usr/bin/env python3
"""
Quick sensor sanity-check node: prints a one-line live summary of
/odom, /imu and /scan so you can confirm everything is publishing
while you drive the robot with teleop or the square demo.

Run:
  ros2 run robbie demo_teleop_watch.py
"""
import math

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu, LaserScan


class SensorWatch(Node):
    def __init__(self):
        super().__init__('demo_teleop_watch')
        self.odom_sub = self.create_subscription(Odometry, 'odom', self.odom_cb, 10)
        self.imu_sub = self.create_subscription(Imu, 'imu', self.imu_cb, 10)
        self.scan_sub = self.create_subscription(LaserScan, 'scan', self.scan_cb, 10)

        self._odom = None
        self._imu = None
        self._scan_min = None

        self.timer = self.create_timer(0.5, self.print_summary)

    def odom_cb(self, msg: Odometry):
        self._odom = msg

    def imu_cb(self, msg: Imu):
        self._imu = msg

    def scan_cb(self, msg: LaserScan):
        finite = [r for r in msg.ranges if math.isfinite(r)]
        self._scan_min = min(finite) if finite else float('nan')

    def print_summary(self):
        if self._odom is None:
            self.get_logger().info('Waiting for /odom, /imu, /scan ...')
            return

        p = self._odom.pose.pose.position
        yaw = self._quat_to_yaw(self._odom.pose.pose.orientation)
        line = f'odom xy=({p.x:+.2f},{p.y:+.2f}) yaw={math.degrees(yaw):+6.1f} deg'

        if self._imu is not None:
            az = self._imu.linear_acceleration.z
            line += f' | imu az={az:+.2f} m/s^2'

        if self._scan_min is not None:
            line += f' | scan min_range={self._scan_min:.2f} m'

        self.get_logger().info(line)

    @staticmethod
    def _quat_to_yaw(q):
        siny_cosp = 2.0 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
        return math.atan2(siny_cosp, cosy_cosp)


def main(args=None):
    rclpy.init(args=args)
    node = SensorWatch()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
