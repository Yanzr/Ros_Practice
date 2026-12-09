#!/usr/bin/env python3
import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node


class CircleDriver(Node):
    def __init__(self):
        super().__init__('circle_driver')
        self.declare_parameter('speed', 1.0)
        self.declare_parameter('turn_rate', 1.0)
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.create_timer(0.1, self.send_velocity)

    def send_velocity(self):
        command = Twist()
        command.linear.x = self.get_parameter('speed').value
        command.angular.z = self.get_parameter('turn_rate').value
        self.publisher.publish(command)


def main():
    rclpy.init()
    driver = CircleDriver()
    try:
        rclpy.spin(driver)
    except KeyboardInterrupt:
        pass
    finally:
        driver.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
