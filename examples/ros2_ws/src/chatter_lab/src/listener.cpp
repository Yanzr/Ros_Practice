#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

int main(int argc, char **argv) {
  rclcpp::init(argc, argv);
  auto node = rclcpp::Node::make_shared("lab_listener");
  auto subscription = node->create_subscription<std_msgs::msg::String>(
      "lab_chatter", 10, [&](std_msgs::msg::String::ConstSharedPtr message) {
        RCLCPP_INFO(node->get_logger(), "Received: %s", message->data.c_str());
      });

  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
