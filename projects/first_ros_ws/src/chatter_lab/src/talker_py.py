import  rclpy
from rclpy.node import Node
from std_msgs.msg import String


class Talker(Node):
    def __init__(self):
        super().__init__('lab_talker_py')
        self.publisher = self.create_publisher(String, 'lab_chatter',10)
        self.count=0
        self.timer = self.create_timer(1.0, self.send_message)
        def send_message(self):
            message = String()
            message.data = f'liuyuhang123: {self.count}'
            self.publisher.publish(message)
            self.count += 1

def main():
    rclpy.init()
    node = Talker()
    try:
        rclpy.spin(node)
     except KeyboardInterrupt:
            pass
    finally:
                node.destroy_node()
                rclpy.shutdown()

if __name__ == '__main__':
    main()
    

