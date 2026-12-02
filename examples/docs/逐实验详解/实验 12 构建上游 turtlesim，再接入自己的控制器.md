---
title: "实验 12 构建上游 turtlesim，再接入自己的控制器"
tags:
  - ros2/humble
  - ros2/实验
---

# 实验 12 构建上游 turtlesim，再接入自己的控制器

[[从这里开始#12 构建上游 turtlesim，再接入自己的控制器|返回本节清单]]

## 从哪里开始

每个新开的 Ubuntu 标签页先执行 `source /opt/ros/humble/setup.bash`。 先完成实验 11 下载源码，另开只加载 Humble 的终端。

## 按行执行与理解

### 第 1 条 · 终端 A

```bash
source /opt/ros/humble/setup.bash
```

在新终端加载系统 ROS 作为下层环境。

### 第 2 条 · 终端 A

```bash
cd ~/open_ros_ws
```

进入准备好的上游工作空间根目录。

### 第 3 条 · 终端 A

```bash
rosdep install --from-paths src/ros_tutorials/turtlesim --ignore-src -r -y
```

按 package.xml 查系统依赖。--ignore-src 忽略已经有源码的包，-r 出错后继续处理其他依赖，-y 同意安装。缺权限时由管理员按需处理。

### 第 4 条 · 终端 A

```bash
colcon build --packages-select turtlesim --allow-overriding turtlesim
```

构建同名包并允许覆盖下层的预装版本。这会影响随后加载该工作空间的终端。

### 第 5 条 · 终端 A

```bash
source install/setup.bash
```

加载上游工作空间，查找顺序优先此处的 turtlesim。

### 第 6 条 · 终端 A

```bash
ros2 pkg prefix turtlesim
```

核对路径指向 ~/open_ros_ws 下的 install，确认当前用到哪个版本。

### 第 7 条 · 终端 A

```bash
ros2 run turtlesim turtlesim_node
```

启动刚构建的上游程序。B 按实验 09 加载教学空间并运行控制器。

## 知道自己做对了

prefix 指向本地源码构建安装目录，另一个工作空间里的控制器仍能与它通信。

> [!warning] 卡住时先看这里
> 若 prefix 仍指向 /opt/ros，查看 colcon 是否成功，再 source 本空间的 install。

## 数据怎么走

先记安装版的路径，再记源码版路径。可执行程序位置确立后，分别查看双方的 /turtle1/cmd_vel 类型是否相同。

## 原理补充与自测

**边做边读**　rosdep 根据包声明准备系统依赖，colcon 调用构建工具编译和安装，source 改变本终端查找软件包的顺序。三个步骤分别解决不同问题。

**观察任务**　在新终端只加载 /opt/ros/humble 后查一次 turtlesim 的 prefix，再加载 ~/open_ros_ws/install/setup.bash 查第二次。记录两个路径。

**自测与答案**　模拟器和控制器分属两个工作空间，为何仍能通信？程序启动后按 ROS 域、话题名、类型及兼容 QoS 建立通信，源码可以放在不同目录。

新开 Ubuntu 终端。首次源码构建需要 Qt 等开发依赖。已配置 rosdep 时，在源码工作空间安装声明的依赖；出现 sudo 提示时使用有管理员权限的账号处理系统依赖，日常账号负责构建。若两个账号分开，管理员运行 rosdep 时将下方路径换成日常账号可访问的源码路径。

prefix 应指向自己家目录里的 open_ros_ws/install/turtlesim。另开终端加载实验 9 的工作空间，运行 `ros2 run turtle_driver waypoints`。源码构建的模拟器显示运动，控制器打印 Arrived，说明两个独立工作空间通过同一套 ROS 接口完成了协作。若系统只装了小鱼的 rosdepc，可用 rosdepc 替换本节的 rosdep。


## Git 逐行操作

查询上游仓库，随后把构建结果写入学习记录。

- `git -C `  
  /open_ros_ws/src/ros_tutorials status --short --branch

[[Git与ROS联合实验|查看练习仓库的结构与同步流程]]
