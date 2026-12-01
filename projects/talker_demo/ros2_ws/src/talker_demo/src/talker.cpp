// 最小版 talker —— 对照 /opt/ros/humble/lib/demo_nodes_cpp/talker 的原理
#include <chrono>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

using namespace std::chrono_literals;  // 让 500ms 这种写法可用

class Talker : public rclcpp::Node
{
public:
  Talker() : Node("my_talker"), count_(0)
  {
    // 1) 声明一个参数：名字 prefix，默认值 "Hello World: "
    //    命令行/launch 里可以改它，不改就用默认值
    prefix_ = this->declare_parameter<std::string>("prefix", "Hello World: ");

    // 2) 创建发布者：往话题 "chatter" 发，消息类型 std_msgs/msg/String，队列长度 10
    publisher_ = this->create_publisher<std_msgs::msg::String>("chatter", 10);

    // 3) 创建一个 500ms 触发一次的定时器，相当于循环体
    timer_ = this->create_wall_timer(500ms, [this]() { this->timer_callback(); });
  }

private:
  void timer_callback()
  {
    auto message = std_msgs::msg::String();
    message.data = prefix_ + std::to_string(count_++);
    RCLCPP_INFO(this->get_logger(), "发布: '%s'", message.data.c_str());
    publisher_->publish(message);
  }

  std::string prefix_;
  size_t count_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr publisher_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);                        // 初始化 ROS 2 客户端库
  rclcpp::spin(std::make_shared<Talker>());        // 进入事件循环，直到 Ctrl+C
  rclcpp::shutdown();
  return 0;
}
