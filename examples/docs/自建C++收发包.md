# 第一个 C++ 功能包

这个实验有两个你能直接修改的源文件。[发送端 talker.cpp](../ros2_ws/src/chatter_lab/src/talker.cpp) 每秒发布一条字符串，[接收端 listener.cpp](../ros2_ws/src/chatter_lab/src/listener.cpp) 收到一条就打印。两个进程用 /lab_chatter 交换消息，可以和官方 /chatter 示例同时运行。

## 1　亲手创建包骨架

以下命令在 Ubuntu 终端执行。项目里已经有完成版 chatter_lab。为了练习创建过程，在家目录用同一个包名生成一份独立骨架。

```bash
source /opt/ros/humble/setup.bash
mkdir -p ~/first_ros_ws/src
cd ~/first_ros_ws/src
ros2 pkg create --build-type ament_cmake --license MIT chatter_lab --dependencies rclcpp std_msgs
ls chatter_lab
```

第一次运行 create 时，目标目录 chatter_lab 应还不存在。package.xml 声明包名和依赖。CMakeLists.txt 描述哪些源文件需要编译、链接哪些库、生成的程序安装在哪里。rclcpp 提供 C++ 节点 API，std_msgs 提供字符串消息类型。

用编辑器新建 chatter_lab/src/talker.cpp 和 chatter_lab/src/listener.cpp，照着本指南开头链接的源码写一遍。这个练习副本只有两个 C++ 文件。打开刚生成的 CMakeLists.txt，保留已有的 find_package 声明，在最后的 `ament_package()` **前面**加入下面五行。

```cmake
add_executable(talker src/talker.cpp)
ament_target_dependencies(talker rclcpp std_msgs)
add_executable(listener src/listener.cpp)
ament_target_dependencies(listener rclcpp std_msgs)
install(TARGETS talker listener DESTINATION lib/${PROJECT_NAME})
```

每对命令先给一个可执行程序命名、指定它的源码，再告诉构建工具它要用的库。最后一行让安装阶段将两个程序放到包前缀下的 lib/chatter_lab。以后改发送周期，只需改源码、构建并重启发送端。要增加独立的 C 程序或安装 Python 脚本时，再对照[三种语言的完整构建配置](../ros2_ws/src/chatter_lab/CMakeLists.txt)。C 版本从程序入口到退出的细节见 [talker_c 逐行讲义](talker_c逐行讲义.md)。

## 2　构建并检查产物

```bash
cd ~/first_ros_ws
colcon build --packages-select chatter_lab
source install/setup.bash
ros2 pkg prefix chatter_lab
ros2 pkg executables chatter_lab
```

prefix 应指向自己的 first_ros_ws/install/chatter_lab，executables 应列出 talker 和 listener。实际运行文件在 install/chatter_lab/lib/chatter_lab/，能编辑的 C++ 源码仍在 src/chatter_lab/src/。若想先运行完成版，把上面第一行换成 cd /mnt/d/Project/Linux/ROS入门/examples/ros2_ws，并在后续标签页加载对应的 install/setup.bash。

## 3　用三个 Ubuntu 标签页观察通信

每个新标签页先执行 `source ~/first_ros_ws/install/setup.bash`。A 运行 `ros2 run chatter_lab talker`，B 运行 `ros2 run chatter_lab listener`。A 打印 Sent，B 打印 Received。

C 执行：

```bash
ros2 node list
ros2 node info /lab_talker
ros2 node info /lab_listener
ros2 topic info /lab_chatter -v
ros2 topic echo /lab_chatter --once
```

从 node info 找到两个节点分别发布和订阅的 /lab_chatter。从 topic info 找到消息类型 std_msgs/msg/String 和双方端点。echo 本身会临时增加一个订阅者。A 中的定时器每秒执行一次回调，填充 String 的 data 并调用 publish。B 的 spin 等待事件并在收到数据后调用接收回调。先停止 A，再从 C 发一条自定义数据，检查 B 是否照样收到：

```bash
ros2 topic pub --once /lab_chatter std_msgs/msg/String "{data: 'Hello from terminal C'}"
```

## 4　改一行，走完编辑、编译、运行

停止 A，把 talker.cpp 中 seconds(1) 改成 seconds(2)。回到工作空间根目录，重新运行 colcon build --packages-select chatter_lab，再运行 talker。B 可以继续运行，你应该看到消息改成每两秒一条。最后在仍运行程序的标签页按 Ctrl+C。
