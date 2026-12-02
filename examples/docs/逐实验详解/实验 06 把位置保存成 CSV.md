---
title: "实验 06 把位置保存成 CSV"
tags:
  - ros2/humble
  - ros2/实验
---

# 实验 06 把位置保存成 CSV

[[从这里开始#06 把位置保存成 CSV|返回本节清单]]

## 从哪里开始

每个新开的 Ubuntu 标签页先执行 `source /opt/ros/humble/setup.bash`。 在 A 启动 turtlesim；B 加载 Humble 后运行采样。 模拟器的启动命令为 `ros2 run turtlesim turtlesim_node`。涉及实验 04 的自建节点时，加载教学安装环境。

## 按行执行与理解

### 第 1 条 · 终端 B

```bash
ros2 topic echo /turtle1/pose --csv | head -n 10 > ~/pose-sample.csv
```

echo 将消息转为 CSV 行，竖线把输出送给 head。head 取十行，> 覆盖写入家目录文件。字段顺序用接口定义核对。

### 第 2 条 · 终端 B

```bash
wc -l ~/pose-sample.csv
```

统计换行数，正常采集后显示 10。

### 第 3 条 · 终端 B

```bash
head -n 2 ~/pose-sample.csv
```

只显示文件前两行，比较静止时各列。

### 第 4 条 · 终端 B

```bash
ros2 interface show turtlesim/msg/Pose
```

查看 Pose 中 x、y、theta 和速度字段的顺序。需要移动样本时保持另一个终端的键盘控制在运行。

## 知道自己做对了

静止样本的位置列相近，移动样本的时间顺序中至少有一个位置分量变化。

> [!warning] 卡住时先看这里
> 若 wc 显示零行，回 A 看模拟器是否还在，再用 echo --once 单独验证订阅。

## 数据怎么走

对照 CSV 的首行与 Pose 定义。用 Excel 打开家目录文件时，可先复制到 D 盘练习目录。B 的管道达到十行时结束，记录 Ctrl+C 只影响当前标签页的任务。

## 原理补充与自测

**边做边读**　echo 把每条 Pose 展成一行，| 把输出交给 head，-n 10 只取前十行，> 写入指定文件。~ 是当前 Ubuntu 用户的家目录。

**观察任务**　先在海龟静止时取样，再按住前进键另存为 pose-moving.csv。用 head 比较两份文件，并用接口定义辨认 x、y 和 theta。

**自测与答案**　为什么 wc -l 两次都可能是 10？它只数换行。想证明海龟动过，需要比较字段数值。再次使用同一输出名会覆盖旧样本。

A 运行 `ros2 run turtlesim turtlesim_node`。B 运行下面两行，把姿态消息的前十行保存到自己的家目录，再检查行数。

用 `head -n 2 ~/pose-sample.csv` 看两行数据，用 `ros2 interface show turtlesim/msg/Pose` 对照字段顺序。海龟静止时，位置应保持一致。管道符把左侧命令的输出交给右侧命令。


## Git 逐行操作

在 me 先建 `csv-notes.md`，记录字段和两组采样。

- `git check-ignore -v build install log`  
  显示忽略规则来源和匹配行
- `git add csv-notes.md`  
  仅选观察笔记
- `git diff --cached`  
  查看暂存的内容
- `git commit -m "记录 Pose CSV 字段"`  
  保存结果

[[Git与ROS联合实验|查看练习仓库的结构与同步流程]]
