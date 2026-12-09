cmake_minimum_required(VERSION 3.8)
project(chatter_lab2)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclpy REQUIRED)
find_package(std_msgs REQUIRED)
# uncomment the following section in order to fill in
# further dependencies manually.
# find_package(<dependency> REQUIRED)

#C/C++语言写法
#add_executable(talker_py src/talker_py.py)
#ament_target_dependencies(talker_py rclpy std_msgs)
#add_executable(listener_py src/listener_py.py)
#ament_target_dependencies(listener_py rclpy std_msgs)

#install(TARGETS talker_py listener_py DESTINATION lib/${PROJECT_NAME})

install(PROGRAMS src/talker_py.py DESTINATION lib/${PROJECT_NAME} RENAME talker_py)
install(PROGRAMS src/listener_py.py DESTINATION lib/${PROJECT_NAME} RENAME listener_py)
ament_package()
