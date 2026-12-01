cmake_minimum_required(VERSION 3.8)
project(talker_demo)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)

# 可执行文件名 -> 源文件
add_executable(my_talker src/talker.cpp)
ament_target_dependencies(my_talker rclcpp std_msgs)

add_executable(my_listener src/listener.cpp)
ament_target_dependencies(my_listener rclcpp std_msgs)

# 关键一步：把可执行文件装到 install/talker_demo/lib/talker_demo/
install(TARGETS
  my_talker
  my_listener
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
