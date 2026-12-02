---
title: "实验 01 用 Linux 管理 D 盘文件"
tags:
  - ros2/humble
  - ros2/实验
---

# 实验 01 用 Linux 管理 D 盘文件

[[从这里开始#01 用 Linux 管理 D 盘文件|返回本节清单]]

## 从哪里开始

在 Ubuntu 执行；确认 projects/notes 目录存在。

## 按行执行与理解

### 第 1 条 · 终端 A

```bash
cd /mnt/d/Project/Linux/ROS入门/projects/notes
```

cd 切换当前目录。/mnt/d 是 Ubuntu 看到的 D 盘入口，后面的目录和 Windows 中逐段对应。

### 第 2 条 · 终端 A

```bash
pwd
```

打印当前目录的完整路径。先确认输出以 projects/notes 结尾，再创建文件。

### 第 3 条 · 终端 A

```bash
mkdir -p 我的练习
```

创建子文件夹。-p 允许目录已经存在，也可补建缺失的上级目录。

### 第 4 条 · 终端 A

```bash
cd 我的练习
```

使用相对路径进入刚创建的子目录。只影响这个终端接下来从哪里读写。

### 第 5 条 · 终端 A

```bash
echo '第一次运行 Ubuntu 实验' >> 学习日志.txt
```

echo 输出文字和换行。单引号把整句话作为一项参数。>> 追加到末尾，文件不存在时自动创建。

### 第 6 条 · 终端 A

```bash
ls -lh
```

用长格式列目录，-h 把大小换成易读单位。你应看到学习日志.txt。

### 第 7 条 · 终端 A

```bash
cat 学习日志.txt
```

把文件全文打印到屏幕；想打开 Windows 目录，在资源管理器地址栏粘贴 D:\Project\Linux\ROS入门\projects\notes\我的练习。

### 第 8 条 · 终端 A

```bash
grep Ubuntu 学习日志.txt
```

逐行寻找大小写相符的 Ubuntu，只输出命中的行。改搜 ubuntu 时看是否还会匹配。

## 知道自己做对了

能在 Windows 资源管理器找到文件，且 cat 与 grep 显示同一行。

> [!warning] 卡住时先看这里
> cd 报错先运行 pwd 并检查 ROS入门 和目录名；同一步多跑得到多行，检查是否用了 >>。

## 数据怎么走

文件练习可在修改后用 nano 打开。假设现在的路径是 projects/notes，而学习日志在其子目录，cat 直接输入文件名时会找哪里？先用 pwd 作证，再用相对路径访问。

## 原理补充与自测

**边做边读**　cd 改变当前终端所在的目录，pwd 打印这个位置。/mnt/d 对应 Windows 的 D 盘。mkdir -p 可以一次建立多级目录，已有目录也能继续用。

**观察任务**　echo 产生一行文字，>> 把它追加到文件末尾；ls -lh 看文件大小，cat 看全文，grep 只打印含指定文字的行。

**自测与答案**　连续运行两次 echo 后会怎样？用 wc -l 学习日志.txt 数行。每执行一次就增加一行；文件名和 Ubuntu 的大小写都按实际内容填写。

在 Windows 打开本指南所在文件夹，再在 Ubuntu 运行下面的命令，观察两个窗口。

刷新 Windows 文件夹，打开「我的练习」。两个系统看到的是同一个文本文件。试试用 nano 学习日志.txt 编辑，Ctrl+O、回车保存，Ctrl+X 退出。再次运行 cat 检查内容。


## Git 逐行操作

在教学仓库根目录运行。终端 A 做完文件练习后进入 `/mnt/d/Project/Linux/ROS入门`。

- `git status -sb`  
  显示当前分支和简短状态
- `git status --short -- projects/notes`  
  只查笔记目录

[[Git与ROS联合实验|查看练习仓库的结构与同步流程]]
