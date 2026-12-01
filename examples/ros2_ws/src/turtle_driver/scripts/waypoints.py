#!/usr/bin/env python3
import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from turtlesim.msg import Pose


class Waypoints(Node):
    def __init__(self):
        super().__init__('waypoints')
        self.targets = [(7.0, 5.5)]
        if self.declare_parameter('patrol', False).value:
            self.targets.extend([(7.0, 7.0), (5.5, 7.0), (5.5, 5.5)])
        self.velocity = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)
        self.create_subscription(Pose, 'turtle1/pose', self.on_pose, 10)

    def on_pose(self, pose):
        if not self.targets:
            return
        x, y = self.targets[0]
        dx, dy = x - pose.x, y - pose.y
        distance = math.hypot(dx, dy)
        command = Twist()
        if distance < 0.08:
            self.targets.pop(0)
            self.get_logger().info(f'Arrived ({x}, {y})')
        else:
            error = math.atan2(dy, dx) - pose.theta
            error = math.atan2(math.sin(error), math.cos(error))
            command.angular.z = max(-3.0, min(3.0, 4.0 * error))
            command.linear.x = min(2.0, 2.0 * distance) * max(0.0, math.cos(error))
        self.velocity.publish(command)


def main():
    rclpy.init()
    node = Waypoints()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
