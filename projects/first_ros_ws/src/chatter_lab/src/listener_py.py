import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class linstener(Node):
    def __init(self):
        super().__init__('lab_listener_py')
        self.subscription = self.create_subscription(
            String, 'lab_chatter', self.receive_message, 10
        )
    def receive_message(self,message):
        self.get_logger().info(f'Received: {message.data}')

def main():
    rclpy.init()
    node = linstener()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()