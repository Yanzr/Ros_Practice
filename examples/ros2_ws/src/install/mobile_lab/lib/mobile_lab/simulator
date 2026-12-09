#!/usr/bin/env python3
"""Ideal plane: metres, seconds, radians. Origin inside an asymmetric room."""
import math
from geometry_msgs.msg import TransformStamped, Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from tf2_ros import TransformBroadcaster

WIDTH = 0.36
WALLS = [(-4, -3, 4, -3), (4, -3, 4, 3), (4, 3, -4, 3), (-4, 3, -4, -3),
         (2, -2, 2, -1), (-3, 1, -2, 1)]


def hit_distance(x, y, angle):
    dx, dy = math.cos(angle), math.sin(angle)
    best = float('inf')
    for ax, ay, bx, by in WALLS:
        sx, sy = bx - ax, by - ay
        det = dx * sy - dy * sx
        if abs(det) < 1e-10:
            continue
        t = ((ax - x) * sy - (ay - y) * sx) / det
        u = ((ax - x) * dy - (ay - y) * dx) / det
        if 0.05 <= t <= 12 and 0 <= u <= 1:
            best = min(t, best)
    return best


class Simulator(Node):
    def __init__(self):
        super().__init__('mobile_sim')
        self.declare_parameter('wheel_bias', 0.0)
        self.true_pose = [0., 0., 0.]
        self.odom_pose = [0., 0., 0.]
        self.command = Twist()
        self.last = self.get_clock().now()
        self.received = self.last
        self.odom = self.create_publisher(Odometry, 'odom', 10)
        self.scan = self.create_publisher(LaserScan, 'scan', 10)
        self.tf = TransformBroadcaster(self)
        self.create_subscription(Twist, 'cmd_vel', self.set_command, 10)
        self.create_timer(0.1, self.tick)

    def set_command(self, command):
        self.command = command
        self.received = self.get_clock().now()

    @staticmethod
    def advance(pose, left, right, dt):
        distance = (left + right) * 0.5 * dt
        turn = (right - left) / WIDTH * dt
        mid = pose[2] + turn / 2
        pose[0] += distance * math.cos(mid)
        pose[1] += distance * math.sin(mid)
        pose[2] += turn

    def tick(self):
        now = self.get_clock().now()
        dt = min(0.25, max(0., (now - self.last).nanoseconds * 1e-9))
        self.last = now
        v, w = self.command.linear.x, self.command.angular.z
        if (now - self.received).nanoseconds > 600_000_000:
            v = w = 0.
        left, right = v - w * WIDTH / 2, v + w * WIDTH / 2
        self.advance(self.true_pose, left, right, dt)
        measured_right = right * (1 + self.get_parameter('wheel_bias').value)
        self.advance(self.odom_pose, left, measured_right, dt)
        x, y, yaw = self.odom_pose
        frame = TransformStamped()
        frame.header.stamp = now.to_msg()
        frame.header.frame_id, frame.child_frame_id = 'odom', 'base_link'
        frame.transform.translation.x, frame.transform.translation.y = x, y
        frame.transform.rotation.z = math.sin(yaw / 2)
        frame.transform.rotation.w = math.cos(yaw / 2)
        self.tf.sendTransform(frame)
        odom = Odometry()
        odom.header, odom.child_frame_id = frame.header, 'base_link'
        odom.pose.pose.position.x, odom.pose.pose.position.y = x, y
        odom.pose.pose.orientation = frame.transform.rotation
        odom.twist.twist.linear.x = (left + measured_right) / 2
        odom.twist.twist.angular.z = (measured_right - left) / WIDTH
        self.odom.publish(odom)
        scan = LaserScan()
        scan.header.stamp, scan.header.frame_id = now.to_msg(), 'laser'
        scan.angle_min, scan.angle_increment = -math.pi, math.pi / 180
        scan.angle_max = math.radians(179)
        scan.range_min, scan.range_max = 0.05, 12.
        scan.scan_time = 0.1
        x, y, yaw = self.true_pose
        scan.ranges = [hit_distance(x, y, yaw + math.radians(i)) for i in range(-180, 180)]
        self.scan.publish(scan)


def main():
    rclpy.init()
    node = Simulator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
