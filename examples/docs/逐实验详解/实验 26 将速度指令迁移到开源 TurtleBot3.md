---
title: "实验 26 将速度指令迁移到开源 TurtleBot3"
tags:
  - ros2/humble
  - ros2/实验
---

# 实验 26 将速度指令迁移到开源 TurtleBot3

[[从这里开始#26 将速度指令迁移到开源 TurtleBot3|返回本节清单]]

## 从哪里开始

每个新开的 Ubuntu 标签页先执行 `source /opt/ros/humble/setup.bash`。 关闭其他场景并加载工作空间。需要已安装的 TurtleBot3 Gazebo 依赖。 在新终端加载实验 18 的教学安装环境。

## 按行执行与理解

### 第 1 条 · 终端 A

```bash
ros2 launch mobile_lab burger.launch.py
```

启动 Gazebo 本地房间和 Burger 模型。无窗口时在末尾加 gui:=false。

### 第 2 条 · 终端 B

```bash
ros2 topic echo /clock --once
```

读取一次仿真时钟；间隔片刻再读一次，确认时间在增加。

### 第 3 条 · 终端 B

```bash
ros2 topic echo /odom --once --field pose.pose.position
```

记录运动前的位置。

### 第 4 条 · 终端 B

```bash
ros2 topic pub -r 10 -t 20 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.12}}'
```

按 10 Hz 给 20 条前进指令。线速度是每秒 0.12 米。

### 第 5 条 · 终端 B

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist '{}'
```

发送一个各分量均为零的 Twist，请求停车。

### 第 6 条 · 终端 B

```bash
ros2 topic echo /odom --once --field pose.pose.position
```

记录运动后的位置，用两点距离估算位移。

### 第 7 条 · 终端 B

```bash
ros2 topic hz /scan
```

观察 Gazebo 雷达是否持续产出数据。先停 B 的测频，再停 A 的 launch。

## 知道自己做对了

/clock 前进，/scan 有帧，前后 /odom 可算出非零位移。

> [!warning] 卡住时先看这里
> 时间不变先看 Gazebo 是否暂停；用 gui:=false 可单独练 ROS 数据接口。

## 数据怎么走

把 Gazebo 时钟、里程计、激光与速度四个接口排成一列，标出发布端和使用端。完成后可按 [[机器人仿真|Nav2 扩展与验证记录]] 接入已保存的地图。

## 原理补充与自测

**边做边读**　Gazebo 负责推进模拟时间和物理运动；机器人模型把 /cmd_vel 转成驱动，传感器提供 /scan 和 /odom。RViz 若接入，则负责显示这些 ROS 数据。

**观察任务**　先确认 /clock 在前进，再各读一次运动前后的里程计。用两点距离 sqrt((x₂−x₁)²+(y₂−y₁)²) 估算位移，注明使用的是 odom 坐标。

**自测与答案**　同一个 Twist 能从简化车搬到 Burger，位移一定相同吗？接口只约定命令字段，实际响应还受模型、物理步进和命令持续时间影响。

关闭上一个场景。A 执行 `ros2 launch mobile_lab burger.launch.py`。本地练习世界使用地板和碰撞墙，机器人、轮子和激光来自 ROBOTIS 的 TurtleBot3 Burger，Gazebo Classic 负责物理步进。若仅观察数据可加 `gui:=false`。

记录前后坐标并估算位移。发布次数给出的是命令流持续时间，仿真步进速度和实际执行时间都会影响结果。打开官方世界可运行 `TURTLEBOT3_MODEL=burger ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py`。对比其 world 文件和本地 [room.world](../../ros2_ws/src/mobile_lab/config/room.world) 中的障碍布局，再看模型插件如何向 ROS 发布激光与里程计。[ROBOTIS Humble 仿真源码](https://github.com/ROBOTIS-GIT/turtlebot3_simulations/tree/humble)

**项目记录**　保留一张 RViz 图、一份栅格地图、一个可复现的失败目标和一组到点误差。记录使用的模型、地图分辨率、机器人半径、初始位姿与目标位姿，读者才能复现实验。

## 源码逐行说明

### burger.launch.py · 第 1～29 行

[打开本机源码](../../ros2_ws/src/mobile_lab/launch/burger.launch.py)。先读左边的原代码，再对照解释。源码中的空白行用于分段。

- **第 1 行**　`"""Offline practice world with ROBOTIS Burger and the Gazebo ROS plugins."""`
  说明使用本地场景和上游 Gazebo 模型。
- **第 2 行**　`from pathlib import Path`
  用 Path 拼装路径。
- **第 3 行**　`from ament_index_python.packages import get_package_share_directory`
  在安装索引中找各包目录。
- **第 4 行**　`from launch import LaunchDescription`
  引入启动动作容器。
- **第 5 行**　`from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable`
  导入参数、嵌套启动和环境变量设置。
- **第 6 行**　`from launch.conditions import IfCondition`
  引入条件启动。
- **第 7 行**　`from launch.launch_description_sources import PythonLaunchDescriptionSource`
  指定被嵌套的文件是 Python launch。
- **第 8 行**　`from launch.substitutions import LaunchConfiguration`
  获取启动参数。
- **第 11 行**　`def generate_launch_description():`
  定义启动入口。
- **第 12 行**　`lab = Path(get_package_share_directory('mobile_lab'))`
  定位本地场景包。
- **第 13 行**　`tb = Path(get_package_share_directory('turtlebot3_gazebo')) / 'launch'`
  找 TurtleBot3 的 launch 目录。
- **第 14 行**　`gz = Path(get_package_share_directory('gazebo_ros')) / 'launch'`
  找 Gazebo ROS 的 launch 目录。
- **第 16 行**　`def include(path, **kwargs):`
  定义简写，接收文件路径与命名参数。
- **第 17 行**　`return IncludeLaunchDescription(PythonLaunchDescriptionSource(str(path)),`
  包装上游启动文件。
- **第 18 行**　`launch_arguments=kwargs.items())`
  把键值对作为它的启动参数。
- **第 20 行**　`return LaunchDescription([`
  返回所有动作。
- **第 21 行**　`DeclareLaunchArgument('gui', default_value='true'),`
  gui 默认真。
- **第 22 行**　`SetEnvironmentVariable('TURTLEBOT3_MODEL', 'burger'),`
  指定选 Burger 型号。
- **第 23 行**　`SetEnvironmentVariable('GAZEBO_MODEL_DATABASE_URI', ''),`
  将远端模型数据库 URI 设为空。
- **第 24 行**　`include(gz / 'gzserver.launch.py', world=str(lab / 'config' / 'room.world')),`
  启动仿真服务器，载入本地 room.world。
- **第 25 行**　`IncludeLaunchDescription(PythonLaunchDescriptionSource(str(gz / 'gzclient.launch.py')),`
  另可启动仿真窗口。
- **第 26 行**　`condition=IfCondition(LaunchConfiguration('gui'))),`
  仅 gui 为真时才开窗口。
- **第 27 行**　`include(tb / 'robot_state_publisher.launch.py', use_sim_time='true'),`
  用仿真时间启动模型状态发布。
- **第 28 行**　`include(tb / 'spawn_turtlebot3.launch.py', x_pose='0.0', y_pose='0.0'),`
  在 x=0、y=0 生成机器人。
- **第 29 行**　`])`
  结束启动计划。

## 配套文件逐行说明

### room.world

[打开本机文件](../../ros2_ws/src/mobile_lab/config/room.world)。

- **第 1 行**　`<sdf version="1.6"><world name="practice">`
  指定 SDF 版本并打开名为 practice 的场景。
- **第 2 行**　`<gravity>0 0 -9.81</gravity>`
  向下设定地球重力。
- **第 3 行**　`<light name="sun" type="directional"><pose>0 0 5 0 0 0</pose><direction>-0.4 0.1 -1</direction><diffuse>1 1 1 1</diffuse></light>`
  放置定向光，指定方向和白色漫反射。
- **第 4 行**　`<model name="floor"><static>true</static><pose>0 0 -0.05 0 0 0</pose><link name="body">`
  定义不会被撞动的地面，盒中心在 z=-0.05 米。
- **第 5 行**　`<collision name="collision"><geometry><box><size>10 8 0.1</size></box></geometry></collision>`
  物理地面厚 0.1 米，顶面因此在 z=0。
- **第 6 行**　`<visual name="visual"><geometry><box><size>10 8 0.1</size></box></geometry></visual>`
  用同尺寸盒子绘制地面。
- **第 7 行**　`</link></model>`
  结束地面 link 和模型。
- **第 8 行**　`<model name="north"><static>true</static><pose>0 3 0.25 0 0 0</pose><link name="body">`
  北墙位于 y=3 米，中心高度 0.25 米。
- **第 9 行**　`<collision name="collision"><geometry><box><size>8 0.1 0.5</size></box></geometry></collision>`
  北墙长沿 x，厚沿 y。
- **第 10 行**　`<visual name="visual"><geometry><box><size>8 0.1 0.5</size></box></geometry></visual>`
  用相同尺寸显示北墙。
- **第 11 行**　`</link></model>`
  结束北墙模型。
- **第 12 行**　`<model name="south"><static>true</static><pose>0 -3 0.25 0 0 0</pose><link name="body">`
  南墙位于 y=-3 米。
- **第 13 行**　`<collision name="collision"><geometry><box><size>8 0.1 0.5</size></box></geometry></collision>`
  设置南墙的物理碰撞盒。
- **第 14 行**　`<visual name="visual"><geometry><box><size>8 0.1 0.5</size></box></geometry></visual>`
  设置南墙的可见外形。
- **第 15 行**　`</link></model>`
  结束南墙模型。
- **第 16 行**　`<model name="east"><static>true</static><pose>4 0 0.25 0 0 0</pose><link name="body">`
  东墙位于 x=4 米。
- **第 17 行**　`<collision name="collision"><geometry><box><size>0.1 6 0.5</size></box></geometry></collision>`
  东墙沿 y 延伸 6 米。
- **第 18 行**　`<visual name="visual"><geometry><box><size>0.1 6 0.5</size></box></geometry></visual>`
  用相同的盒子绘制东墙。
- **第 19 行**　`</link></model>`
  结束东墙模型。
- **第 20 行**　`<model name="west"><static>true</static><pose>-4 0 0.25 0 0 0</pose><link name="body">`
  西墙位于 x=-4 米。
- **第 21 行**　`<collision name="collision"><geometry><box><size>0.1 6 0.5</size></box></geometry></collision>`
  定义西墙碰撞尺寸。
- **第 22 行**　`<visual name="visual"><geometry><box><size>0.1 6 0.5</size></box></geometry></visual>`
  定义西墙视觉尺寸。
- **第 23 行**　`</link></model>`
  结束西墙模型。
- **第 24 行**　`<model name="barrier"><static>true</static><pose>2 -1.5 0.25 0 0 0</pose><link name="body">`
  在场地内加入一段障碍，中心 (2, -1.5)。
- **第 25 行**　`<collision name="collision"><geometry><box><size>0.1 1 0.5</size></box></geometry></collision>`
  设定障碍碰撞形状，沿 y 长 1 米。
- **第 26 行**　`<visual name="visual"><geometry><box><size>0.1 1 0.5</size></box></geometry></visual>`
  设定障碍外观。
- **第 27 行**　`</link></model>`
  结束障碍模型。
- **第 28 行**　`</world></sdf>`
  结束整个 world 与 SDF 文档。

## Git 逐行操作

在 me 的 arm-notes 分支新建 `gazebo-notes.md`，记录模型与运动前后里程计。

- `git add gazebo-notes.md`  
  先新建 Gazebo 笔记，记录命令和里程计结果，再暂存
- `git commit -m "记录 Gazebo 数据接口"`  
  保存仿真观察
- `git switch master`  
  回主线
- `git merge --no-ff arm-notes -m "合入仿真学习记录"`  
  合入机械臂和 Gazebo 成果

[[Git与ROS联合实验|查看练习仓库的结构与同步流程]]
