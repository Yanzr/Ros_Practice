---
title: "实验 18 RViz 看车体、激光与坐标系"
tags:
  - ros2/humble
  - ros2/实验
---

# 实验 18 RViz 看车体、激光与坐标系

[[从这里开始#18 RViz 看车体、激光与坐标系|返回本节清单]]

## 从哪里开始

每个新开的 Ubuntu 标签页先执行 `source /opt/ros/humble/setup.bash`。 第一次运行 mobile_lab，按下方命令构建。各新终端加载同一工作空间。

## 按行执行与理解

### 第 1 条 · 终端 A

```bash
cd /mnt/d/Project/Linux/ROS入门/examples/ros2_ws
```

进入教学工作空间。

### 第 2 条 · 终端 A

```bash
source /opt/ros/humble/setup.bash
```

加载系统 ROS 环境。

### 第 3 条 · 终端 A

```bash
colcon build --packages-select mobile_lab
```

安装本地仿真节点、launch 和模型配置。

### 第 4 条 · 终端 A

```bash
source install/setup.bash
```

加载教学包，新开的 B 也需加载。

### 第 5 条 · 终端 A

```bash
ros2 launch mobile_lab room.launch.py
```

启动房间模型、理想运动仿真和 RViz。按默认配置，此时 SLAM 关闭。

### 第 6 条 · 终端 B

```bash
ros2 run tf2_ros tf2_echo base_link laser
```

持续读取激光坐标相对于车体坐标的变换。找平移第三项 0.260 米，结束观察时只停止 B。

## 知道自己做对了

TF 平移 z 约 0.26 米。能从 URDF 找出固定关节并指出父子系。

> [!warning] 卡住时先看这里
> 图形界面异常时可在启动命令末尾加 rviz:=false 练 TF，后续再检查 WSLg。

## 数据怎么走

/tf_static 提供车体到激光的固定关系，/tf 提供模拟器的运动关系。RViz 的 Fixed Frame 决定以哪套坐标画图。

## 原理补充与自测

**边做边读**　RViz 将话题和坐标变换画在同一个视图里。URDF 中 link 表示零件，joint 描述两个零件如何连接。找出 laser 的父零件以及 origin 的 xyz。

**观察任务**　tf2_echo base_link laser 给出激光坐标系在车体坐标系中的位置。读 Translation 的第三项，应为 0.26 米；画一个侧视草图标出这段高度。

**自测与答案**　关掉 Scan 后还能收到激光数据吗？保留场景，在 B 执行 ros2 topic hz /scan；显示开关和传感器发布各自独立。

A 启动 `ros2 launch mobile_lab room.launch.py`。蓝色长方体是车身，红绿坐标轴分别沿 x、y。左侧 Displays 可分别开关 Robot、Scan、Grid；需要坐标轴时用 Add → TF。俯视视图里地面格线用来估计距离。Map 与 Planned path 在后续实验才有数据。

B 运行 `ros2 run tf2_ros tf2_echo base_link laser`，等待输出，检查平移为 (0, 0, 0.26) 米。打开 [车体模型](../../ros2_ws/src/mobile_lab/config/robot.urdf)，找出对应的固定关节。试着预测：调高安装位置，哪个坐标分量会变化？本例雷达模拟的是水平二维截面，程序只计算平面距离。

## 源码逐行说明

### room.launch.py · 第 1～23 行

[打开本机源码](../../ros2_ws/src/mobile_lab/launch/room.launch.py)。先读左边的原代码，再对照解释。源码中的空白行用于分段。

- **第 1 行**　`from pathlib import Path`
  用 Path 拼文件路径。
- **第 2 行**　`from ament_index_python.packages import get_package_share_directory`
  从已加载 ROS 工作空间定位包的 share 目录。
- **第 3 行**　`from launch import LaunchDescription`
  引入启动动作的容器。
- **第 4 行**　`from launch.actions import DeclareLaunchArgument`
  引入可从命令行设置的启动参数。
- **第 5 行**　`from launch.conditions import IfCondition`
  引入条件启动。
- **第 6 行**　`from launch.substitutions import LaunchConfiguration`
  延迟读取已解析的启动参数。
- **第 7 行**　`from launch_ros.actions import Node`
  Node 负责启动 ROS 程序。
- **第 10 行**　`def generate_launch_description():`
  launch 框架调用这个函数获取启动计划。
- **第 11 行**　`config = Path(get_package_share_directory('mobile_lab')) / 'config'`
  定位安装后的 config 文件夹。
- **第 12 行**　`return LaunchDescription([`
  返回下面一组动作。
- **第 13 行**　`DeclareLaunchArgument('rviz', default_value='true'),`
  rviz 默认开。
- **第 14 行**　`DeclareLaunchArgument('slam', default_value='false'),`
  slam 默认关。
- **第 15 行**　`Node(package='robot_state_publisher', executable='robot_state_publisher',`
  启动模型状态发布器。
- **第 16 行**　`parameters=[{'robot_description': (config / 'robot.urdf').read_text()}]),`
  把 URDF 文件全文作为 robot_description 参数传给它。
- **第 17 行**　`Node(package='mobile_lab', executable='simulator'),`
  启动本地小车模拟器。
- **第 18 行**　`Node(package='slam_toolbox', executable='async_slam_toolbox_node',`
  配置异步 SLAM 节点。
- **第 19 行**　`parameters=[str(config / 'mapping.yaml')],`
  用本地 YAML 填其参数。
- **第 20 行**　`condition=IfCondition(LaunchConfiguration('slam'))),`
  只有 slam 被置真才启动。
- **第 21 行**　`Node(package='rviz2', executable='rviz2', arguments=['-d', str(config / 'room.rviz')],`
  传 -d 让 RViz 读指定布局。
- **第 22 行**　`condition=IfCondition(LaunchConfiguration('rviz'))),`
  只有 rviz 被置真才开界面。
- **第 23 行**　`])`
  结束动作列表。

### robot.urdf · 第 1～5 行

[打开本机源码](../../ros2_ws/src/mobile_lab/config/robot.urdf)。先读左边的原代码，再对照解释。源码中的空白行用于分段。

- **第 1 行**　`<robot name="lab_bot">`
  定义模型名 lab_bot。
- **第 2 行**　`<link name="base_link"><visual><origin xyz="0 0 0.12"/><geometry><box size="0.48 0.36 0.18"/></geometry><material name="blue"><color rgba="0.2 0.4 0.8 1"/></material></visual></link>`
  定义车体坐标 base_link。盒子的长宽高是 0.48、0.36、0.18 米，外观中心沿 z 抬高 0.12 米，RGBA 分别是红绿蓝及不透明度。
- **第 3 行**　`<link name="laser"><visual><geometry><cylinder radius="0.05" length="0.06"/></geometry></visual></link>`
  定义激光的圆柱外观。
- **第 4 行**　`<joint name="laser_mount" type="fixed"><parent link="base_link"/><child link="laser"/><origin xyz="0 0 0.26"/></joint>`
  固定关节把 laser 放在 base_link 正上方 0.26 米。父子 frame 用于 TF，外观不会改变模拟器的二维距离算法。
- **第 5 行**　`</robot>`
  关闭完整机器人模型。

## Git 逐行操作

在 me 的 master 建建图分支。切换后创建 `mapping.md`。

- `git switch -c mapping`  
  在 me 中开建图分支
- `git add mapping.md`  
  暂存车体和传感器坐标系笔记
- `git commit -m "记录小车坐标系"`  
  保存第一个建图准备记录

[[Git与ROS联合实验|查看练习仓库的结构与同步流程]]
