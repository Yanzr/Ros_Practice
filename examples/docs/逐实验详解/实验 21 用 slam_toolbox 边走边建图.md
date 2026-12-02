---
title: "实验 21 用 slam_toolbox 边走边建图"
tags:
  - ros2/humble
  - ros2/实验
---

# 实验 21 用 slam_toolbox 边走边建图

[[从这里开始#21 用 slam_toolbox 边走边建图|返回本节清单]]

## 从哪里开始

每个新开的 Ubuntu 标签页先执行 `source /opt/ros/humble/setup.bash`。 关闭实验 20，按本节命令启用 SLAM。安装环境须包含 slam_toolbox。 在新终端加载实验 18 的教学安装环境。

## 按行执行与理解

### 第 1 条 · 终端 A

```bash
ros2 launch mobile_lab room.launch.py slam:=true
```

原场景先关掉。设置 launch 参数启用 SLAM，在 RViz 把 Fixed Frame 改为 map。

### 第 2 条 · 终端 B

```bash
ros2 topic pub -r 10 -t 45 /cmd_vel geometry_msgs/msg/Twist '{angular: {z: 0.75}}'
```

用一串有限的纯旋转命令增加扫描视角。

### 第 3 条 · 终端 B

```bash
ros2 topic echo /map --once --field info
```

打印栅格地图的宽、高、分辨率等元数据。

### 第 4 条 · 终端 B

```bash
ros2 run tf2_ros tf2_echo map odom
```

查看 SLAM 对里程计参考系的修正。TF 尚未传播时先等几秒。

## 知道自己做对了

至少看到地图元数据，并能按 map → odom → base_link → laser 画出 TF 链。

> [!warning] 卡住时先看这里
> 已有 /scan 却一直等不到 /map 时，先检查 slam:=true、TF 连通性和地图话题。启动文件的每一行见 [[实验 18 RViz 看车体、激光与坐标系#room.launch.py · 第 1～23 行|实验 18 的房间启动文件]]。

## 数据怎么走

先看到 /scan、再看到 /map 和 map 至 odom。把这三个证据按启动时间记录，分清输入、算法输出与坐标关系。

## 原理补充与自测

**边做边读**　SLAM 同时估计机器人在地图中的位置并绘制栅格。激光给出墙与车的相对距离，里程计提供相邻时刻运动的初步估计。

**观察任务**　画出 map → odom → base_link → laser。依次写下谁提供每段变换：slam_toolbox、模拟器、模型状态发布器。再查 /map 的 info。

**自测与答案**　地图有多少格？用实际输出的 width × height 算格数，再把 width × resolution 换成米。格数、米数和激光束数分别描述不同东西。

关闭 A，重新启动 `ros2 launch mobile_lab room.launch.py slam:=true`。RViz 左上角 Global Options → Fixed Frame 改为 map。默认启动时 wheel_bias 为零；要试漂移，可再设置参数。

map 是建图参考系，odom 是局部里程计参考系。SLAM 读取激光和里程计变换，通过扫描匹配估计 map → odom；模拟器发布 odom → base_link，URDF 提供 base_link → laser。对照 [配置](../../ros2_ws/src/mobile_lab/config/mapping.yaml)，追踪这三个 frame 名。实测地图为 160×120 格，分辨率 0.05 m/格。若只在原点转圈就能看见大部分房间，这是由空旷场景与 12 米雷达量程决定的。[上游 slam_toolbox](https://github.com/SteveMacenski/slam_toolbox)

## 源码逐行说明

### mapping.yaml · 第 1～15 行

[打开本机源码](../../ros2_ws/src/mobile_lab/config/mapping.yaml)。先读左边的原代码，再对照解释。源码中的空白行用于分段。

- **第 1 行**　`slam_toolbox:`
  ROS 参数适用于 slam_toolbox 节点。
- **第 2 行**　`ros__parameters:`
  ROS 2 节点参数的保留键。
- **第 3 行**　`mode: mapping`
  选择边走边建图模式。
- **第 4 行**　`odom_frame: odom`
  指定连续但可漂移的局部参考系。
- **第 5 行**　`map_frame: map`
  指定地图的全局参考系。
- **第 6 行**　`base_frame: base_link`
  指定车体参考系。
- **第 7 行**　`scan_topic: /scan`
  订阅激光扫描。
- **第 8 行**　`resolution: 0.05`
  栅格每格 0.05 米。
- **第 9 行**　`map_update_interval: 1.0`
  地图更新间隔 1 秒。
- **第 10 行**　`minimum_travel_distance: 0.12`
  位移门限为 0.12 米，影响接受用于更新的扫描。
- **第 11 行**　`minimum_travel_heading: 0.15`
  转角门限为 0.15 弧度。
- **第 12 行**　`minimum_time_interval: 0.1`
  最小时间间隔 0.1 秒。
- **第 13 行**　`max_laser_range: 12.0`
  雷达最大距离 12 米。
- **第 14 行**　`min_pass_through: 0`
  设置栅格生成所用的最小穿过计数参数。
- **第 15 行**　`min_laser_range: 0.05`
  雷达最小距离 0.05 米。

## Git 逐行操作

在 me 的 mapping 分支给笔记补上 TF 链和地图元数据。

- `git add mapping.md`  
  暂存 TF 链与地图测量
- `git commit -m "记录 SLAM 数据链"`  
  保存链路
- `git diff master...mapping`  
  观察分支上累计变化

[[Git与ROS联合实验|查看练习仓库的结构与同步流程]]
