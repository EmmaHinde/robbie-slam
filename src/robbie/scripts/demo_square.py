#!/usr/bin/env python3
"""
Simple demo: drives the robot in a repeating square by publishing Twist
messages on /cmd_vel. Useful as a quick sanity check that the DiffDrive
plugin, bridge, and odometry are all working.

Run (with the simulation already up):
  ros2 run robbie demo_square.py
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class SquareDemo(Node):
    def __init__(self):
        super().__init__('demo_square')
        self.publisher = self.create_publisher(Twist, 'cmd_vel', 10)

        self.declare_parameter('linear_speed', 0.3)   # m/s
        self.declare_parameter('angular_speed', 0.6)   # rad/s
        self.declare_parameter('side_duration', 3.0)   # s (forward leg)
        self.declare_parameter('turn_duration', 2.9)   # s (~90 deg turn)

        self.linear_speed = self.get_parameter('linear_speed').value
        self.angular_speed = self.get_parameter('angular_speed').value
        self.side_duration = self.get_parameter('side_duration').value
        self.turn_duration = self.get_parameter('turn_duration').value

        # State machine: alternate between "drive straight" and "turn"
        self.state = 'drive'
        self.state_elapsed = 0.0
        self.timer_period = 0.05
        self.timer = self.create_timer(self.timer_period, self.tick)

        self.get_logger().info('Square demo started - publishing to /cmd_vel')

    def tick(self):
        msg = Twist()
        if self.state == 'drive':
            msg.linear.x = self.linear_speed
            msg.angular.z = 0.0
            duration = self.side_duration
        else:
            msg.linear.x = 0.0
            msg.angular.z = self.angular_speed
            duration = self.turn_duration

        self.publisher.publish(msg)
        self.state_elapsed += self.timer_period

        if self.state_elapsed >= duration:
            self.state_elapsed = 0.0
            self.state = 'turn' if self.state == 'drive' else 'drive'

    def stop(self):
        self.publisher.publish(Twist())


def main(args=None):
    rclpy.init(args=args)
    node = SquareDemo()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.stop()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
