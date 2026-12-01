# 个人项目与练习

- `talker_demo/` 是你自己写的 C++ 收发项目。源码在 `ros2_ws/src/talker_demo`，外层保留了构建和运行脚本。
- `notes/` 保存练习日志和后续实验记录。
- `first_ros_ws/` 与 `MyProject/` 保存原来的个人工作目录。

在 Ubuntu 中重新构建并运行收发项目：

```bash
cd /mnt/d/Project/Linux/ROS入门/projects/talker_demo
bash 01_build.sh
bash 02_run.sh
```

每个独立项目可以有自己的 ROS 工作空间。在哪个项目构建，就在哪个终端加载它的 `install/setup.bash`。
