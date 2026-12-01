#!/usr/bin/env python3
import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState


def inverse(x, y):
    a, b = 0.6, 0.4
    cosine = (x*x + y*y - a*a - b*b) / (2*a*b)
    if abs(cosine) > 1 + 1e-10:
        raise ValueError('Target outside reachable annulus')
    q2 = math.acos(max(-1., min(1., cosine)))
    q1 = math.atan2(y, x) - math.atan2(b*math.sin(q2), a+b*math.cos(q2))
    return q1, q2


class Arm(Node):
    def __init__(self):
        super().__init__('arm_ik')
        self.declare_parameter('x', 0.6)
        self.declare_parameter('y', 0.4)
        self.pub = self.create_publisher(JointState, 'joint_states', 10)
        self.create_timer(0.1, self.tick)
        self.previous = None
        self.angles = (0., 0.)

    def tick(self):
        target = tuple(self.get_parameter(k).value for k in ('x', 'y'))
        if target != self.previous:
            try:
                self.angles = inverse(*target)
                self.get_logger().info(f'Angles in radians: {self.angles}')
            except ValueError as error:
                self.get_logger().warn(f'{error}; holding last pose')
            self.previous = target
        state = JointState()
        state.header.stamp = self.get_clock().now().to_msg()
        state.name, state.position = ['j1', 'j2'], list(self.angles)
        self.pub.publish(state)


def main():
    rclpy.init()
    node = Arm()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
