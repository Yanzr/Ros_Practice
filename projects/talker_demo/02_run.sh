#!/usr/bin/env bash
# 让两个节点真的对话起来，并在旁边观察话题/参数
set -o pipefail

WS="/mnt/d/Project/Linux/ROS入门/projects/talker_demo/ros2_ws"
source /opt/ros/humble/setup.bash
cd "$WS" || exit 1
source install/setup.bash

echo "===== 1. 后台启动 talker（发布者）====="
ros2 run talker_demo my_talker > /tmp/my_talker.log 2>&1 &
TALKER_PID=$!
sleep 2

echo "===== 2. 此刻系统里有哪些节点 ====="
ros2 node list

echo
echo "===== 3. 此刻系统里有哪些话题 ====="
ros2 topic list

echo
echo "===== 4. chatter 话题的详细信息（谁在发、谁在收、用什么类型）====="
ros2 topic info /chatter -v

echo
echo "===== 5. 用命令行偷听 3 条消息（不写任何代码也能收数据）====="
timeout 3 ros2 topic echo /chatter --once 2>/dev/null
timeout 2 ros2 topic echo /chatter 2>/dev/null | head -n 8

echo
echo "===== 6. 发布频率 ====="
timeout 4 ros2 topic hz /chatter 2>&1 | head -n 4

echo
echo "===== 7. 这个节点暴露了什么参数 ====="
ros2 param list /my_talker
ros2 param get /my_talker prefix

echo
echo "===== 8. 前台启动 listener，让它和 talker 对话（5 秒）====="
timeout 5 ros2 run talker_demo my_listener
LISTENER_RC=$?

echo
echo "===== 9. 关掉 talker，看它这 5 秒发了什么 ====="
kill $TALKER_PID 2>/dev/null
wait $TALKER_PID 2>/dev/null
cat /tmp/my_talker.log

echo
echo "===== 10. 把参数换掉再启动一次（不改代码）====="
timeout 3 ros2 run talker_demo my_talker --ros-args -p prefix:="你好，ROS: " 2>&1 | head -n 6

exit 0
