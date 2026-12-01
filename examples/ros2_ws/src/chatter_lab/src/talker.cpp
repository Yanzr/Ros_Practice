#include <chrono>
#include <cstddef>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

int main(int argc, char **argv) {
  rclcpp::init(argc, argv);
  auto node = rclcpp::Node::make_shared("lab_talker");
  auto publisher = node->create_publisher<std_msgs::msg::String>("lab_chatter", 10);
  std::size_t count = 0;
  auto timer = node->create_wall_timer(std::chrono::seconds(1), [&]() {
    std_msgs::msg::String message;
    message.data = "Hello from my package: " + std::to_string(count++);
    publisher->publish(message);
    RCLCPP_INFO(node->get_logger(), "Sent: %s", message.data.c_str());
  });

  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
