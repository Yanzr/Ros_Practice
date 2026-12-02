---
title: "实验 16 Linux 故障复现与回归检查"
tags:
  - ros2/humble
  - ros2/实验
---

# 实验 16 Linux 故障复现与回归检查

[[从这里开始#16 Linux 故障复现与回归检查|返回本节清单]]

## 从哪里开始

每个新开的 Ubuntu 标签页先执行 `source /opt/ros/humble/setup.bash`。 沿用实验 13 的 run42 和已加载的工作空间。

## 按行执行与理解

### 第 1 条 · 终端 A

```bash
head -n 1 run42/samples.txt > duplicate.txt
```

取第一行，创建或覆盖练习输入。

### 第 2 条 · 终端 A

```bash
head -n 1 run42/samples.txt >> duplicate.txt
```

追加完全相同的第一行，制造重复时间戳。

### 第 3 条 · 终端 A

```bash
ros2 run localization_lab estimator < duplicate.txt > output.csv 2> error.log
```

把估计值和错误分别写入两个文件。文件描述符 2 是标准错误，通常用于诊断信息。

### 第 4 条 · 终端 A

```bash
echo $?
```

立即打印上条命令的退出码，应为非零。如果先运行其他命令，读到的将是其他命令的结果。

### 第 5 条 · 终端 A

```bash
cat error.log
```

找到 Invalid sample or timestamp 以及导致失败的那一行。

### 第 6 条 · 终端 A

```bash
head -n 2 run42/samples.txt > valid-two.txt
```

从原始文件取两行严格递增的时间，准备健康对照。

### 第 7 条 · 终端 A

```bash
ros2 run localization_lab estimator < valid-two.txt
```

用合法输入重跑。这次应打印表头及两行估计，再用 echo $? 验证状态。

## 知道自己做对了

失败样本的退出码非零，合法样本为零。能说明检查为什么要求时间严格递增。

> [!warning] 卡住时先看这里
> 如果 echo $? 总是 0，确认你在估计器之后立刻执行，没有先 cat。

## 数据怎么走

完整记录坏输入、命令、退出码、错误行和一组合法对照。先确认错误出在解析和时间校验，再考虑改算法。

## 原理补充与自测

**边做边读**　第一次 > 新建或清空练习文件，随后 >> 追加同一条记录。相邻时刻相同会触发 estimator 的 time <= last_time 检查。

**观察任务**　程序把有效记录写到标准输出，错误原因写到标准错误，2> 单独保存后者。运行后马上用 echo $? 读取刚才那条命令的退出码。

**自测与答案**　如何证明查到的是时间问题？用 head -n 2 run42/samples.txt 创建另一份输入，用相同参数重跑。比较退出码、结果行数和错误日志。

故障是连续两条记录时间相同。预期退出码非零，日志包含 Invalid sample or timestamp，output.csv 只包含表头和第一条结果。再用两条时间递增的原始数据重新运行，检查退出码为 0。记录「输入、预期、实际、复现命令」，可作为测试开发岗的缺陷分析样例。

## 源码逐行说明

### estimator.cpp · 第 23～42 行

[打开本机源码](../../ros2_ws/src/localization_lab/src/estimator.cpp)。先读左边的原代码，再对照解释。源码中的空白行用于分段。

- **第 23 行**　`while (rclcpp::ok() && std::getline(std::cin, line)) {`
  ROS 正常且读到一行时继续，读到 EOF 时退出循环。
- **第 24 行**　`std::istringstream row(line);`
  把整行包装成流，按空白取字段。
- **第 25 行**　`double time, speed;`
  定义时间和轮速变量。
- **第 26 行**　`std::string fix, extra;`
  第三列先读成文本，extra 用来识别多余列。
- **第 27 行**　`if (!(row >> time >> speed >> fix) || row >> extra || !std::isfinite(time) ||`
  检查必需列、额外列和时间能否解析为有限量。
- **第 28 行**　`!std::isfinite(speed) || time <= last_time) {`
  检查轮速有限及时间严格递增。
- **第 29 行**　`std::cerr << "Invalid sample or timestamp: " << line << '\n';`
  把坏样本带进错误日志。
- **第 30 行**　`return 2;`
  返回非零状态。
- **第 31 行**　`}`
  结束输入校验。
- **第 32 行**　`position += speed * (time - last_time);`
  速度乘相邻时间差，预测当前位置。
- **第 33 行**　`if (fix != "-") {`
  位置列为减号时跳过修正。
- **第 34 行**　`std::istringstream field(fix);`
  另用一个流解析绝对位置文本。
- **第 35 行**　`double measured;`
  为位置数值分配局部变量。
- **第 36 行**　`if (!(field >> measured) || !std::isfinite(measured) || field >> extra) {`
  仅接受完整的有限浮点数。
- **第 37 行**　`std::cerr << "Invalid position: " << fix << '\n';`
  遇到坏观测时报告其原始字段。
- **第 38 行**　`return 2;`
  返回非零状态。
- **第 39 行**　`}`
  结束观测校验。
- **第 40 行**　`position += gain * (measured - position);`
  观测减预测得残差，再按 gain 把残差的一部分加回去。
- **第 41 行**　`}`
  结束修正分支。
- **第 42 行**　`last_time = time;`
  保存当前样本时间用于下一次差分。

## Git 逐行操作

在 me 的 metrics 分支创建 `failure-notes.md`，记录失败与正常对照。

- `git add failure-notes.md`  
  暂存复现命令和退出码
- `git commit -m "记录重复时间戳故障"`  
  保存可复现故障
- `git show HEAD`  
  核对最后一份快照

[[Git与ROS联合实验|查看练习仓库的结构与同步流程]]
