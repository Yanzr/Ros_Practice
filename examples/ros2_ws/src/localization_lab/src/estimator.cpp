#include <cmath>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include "geometry_msgs/msg/point_stamped.hpp"
#include "rclcpp/rclcpp.hpp"

// Read time, wheel speed and an optional absolute position from standard input.
// The estimator deliberately has no access to the reference trajectory.
int main(int argc, char **argv) {
  rclcpp::init(argc, argv);
  auto node = rclcpp::Node::make_shared("position_estimator");
  auto publisher = node->create_publisher<geometry_msgs::msg::PointStamped>("position", 10);
  const double gain = node->declare_parameter("gain", 0.45);
  if (!(gain >= 0.0 && gain <= 1.0)) {
    std::cerr << "gain must be between 0 and 1\n";
    return 2;
  }
  std::cout << "t,estimate\n" << std::setprecision(12);
  double position = 0.0, last_time = 0.0;
  std::string line;
  while (rclcpp::ok() && std::getline(std::cin, line)) {
    std::istringstream row(line);
    double time, speed;
    std::string fix, extra;
    if (!(row >> time >> speed >> fix) || row >> extra || !std::isfinite(time) ||
        !std::isfinite(speed) || time <= last_time) {
      std::cerr << "Invalid sample or timestamp: " << line << '\n';
      return 2;
    }
    position += speed * (time - last_time);
    if (fix != "-") {
      std::istringstream field(fix);
      double measured;
      if (!(field >> measured) || !std::isfinite(measured) || field >> extra) {
        std::cerr << "Invalid position: " << fix << '\n';
        return 2;
      }
      position += gain * (measured - position);
    }
    last_time = time;
    geometry_msgs::msg::PointStamped message;
    message.header.frame_id = "map";
    message.header.stamp = rclcpp::Time(static_cast<int64_t>(time * 1e9));
    message.point.x = position;
    publisher->publish(message);
    std::cout << time << ',' << position << '\n';
  }
  rclcpp::shutdown();
}
