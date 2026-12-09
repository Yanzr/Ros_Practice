#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class Listener(Node):
    def __init__(self):
        super().__init__('lab_listener_py')
        self.subscription = self.create_subscription(
            String, 'lab_chatter', self.receive_message, 10
        )

    def receive_message(self, message):
        self.get_logger().info(f'Received: {message.data}')


def main():
    rclpy.init()
    node = Listener()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
