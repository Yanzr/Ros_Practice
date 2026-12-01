#!/usr/bin/env bash
# 编译自己的最小 talker/listener 包
set -o pipefail

WS="/mnt/d/Project/Linux/ROS入门/projects/talker_demo/ros2_ws"
source /opt/ros/humble/setup.bash
cd "$WS" || exit 1

echo "===== 1. 我的工作区结构 ====="
find src -maxdepth 3 -type f | sort

echo
echo "===== 2. colcon build ====="
colcon build --packages-select talker_demo 2>&1 | tail -n 12

echo
echo "===== 3. 编译产物装到哪里了 ====="
find install/talker_demo -maxdepth 4 -type f | sort

echo
echo "===== 4. 产物是什么类型（和 /opt/ros 里的 talker 一样）====="
file install/talker_demo/lib/talker_demo/my_talker

echo
echo "===== 5. ROS 2 认得这两个可执行文件 ====="
source install/setup.bash
ros2 pkg executables talker_demo
