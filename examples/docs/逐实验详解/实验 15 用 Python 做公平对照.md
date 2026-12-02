---
title: "实验 15 用 Python 做公平对照"
tags:
  - ros2/humble
  - ros2/实验
---

# 实验 15 用 Python 做公平对照

[[从这里开始#15 用 Python 做公平对照|返回本节清单]]

## 从哪里开始

每个新开的 Ubuntu 标签页先执行 `source /opt/ros/humble/setup.bash`。 在实验 14 的终端里评分，沿用同一批输入。

## 按行执行与理解

### 第 1 条 · 终端 A

```bash
ros2 run localization_lab experiment score run42 run42/baseline.csv
```

从 run42/truth.csv 取参考位置，并按时间与 baseline.csv 对齐，计算全程、中断段和终点误差。

### 第 2 条 · 终端 A

```bash
ros2 run localization_lab experiment score run42 run42/fused.csv
```

保持真值相同，换成融合估计。分别抄下三个指标并加上单位米。

## 知道自己做对了

得到两个 RMSE 和期末有符号误差。写下为何期末准确也可能途中偏差大。

> [!warning] 卡住时先看这里
> 出现时间不匹配时，确认 CSV 和真值都对应同一个 run42。

## 数据怎么走

记录增益、数据目录、样本数、全程 RMSE、中断段 RMSE、末值误差。改变 gain 后使用新文件名，保留旧结果以便比较。

## 原理补充与自测

**边做边读**　score 先按时间核对 truth.csv 与估计 CSV，再逐行算“估计减真值”。平方会使正负误差都计入 RMSE，开方后单位仍是米。

**观察任务**　先对照纯轮速与融合的全程 RMSE，再比较 outage_RMSE。最后看 final_error 的正负，判断最后一个样本估得偏远还是偏近。

**自测与答案**　若终点误差为零，途中就一定准确吗？试算两个误差 1 米、0 米，终点误差是零，全程 RMSE 约为 0.707 米。

两个算法使用同一份输入并按时间对齐。RMSE 是位置误差平方的平均值再开根号，单位是米。[评分代码](../../ros2_ws/src/localization_lab/scripts/experiment.py)另算 20≤t<30 秒中断段的 RMSE，避免全程平均值掩盖局部误差。

| seed=42，600 个样本 | 全程 RMSE | 中断段 RMSE | 终点有符号误差 |
|---|---:|---:|---:|
| 纯轮速积分 | 2.868 m | 2.130 m | +4.888 m |
| 固定增益 0.45 | 0.270 m | 0.362 m | +0.059 m |

动手任务：用上述命令分别试 0.15、0.8，保存成不同 CSV。固定你选的参数后，用 seed 43、44 生成两个新目录再评测。保留表现较差的结果，解释增益变大时观测噪声如何传进估计。

## 源码逐行说明

### experiment.py · 第 27～45 行

[打开本机源码](../../ros2_ws/src/localization_lab/scripts/experiment.py)。先读左边的原代码，再对照解释。源码中的空白行用于分段。

- **第 27 行**　`def score(folder, estimate):`
  定义评分，传入数据目录和待评分文件路径。
- **第 28 行**　`with (folder / 'truth.csv').open() as reference, estimate.open() as result:`
  通过 with 打开两份输入。
- **第 29 行**　`truth = list(csv.DictReader(reference))`
  按真值表头读取键值行。
- **第 30 行**　`rows = list(csv.DictReader(result))`
  按估计表头读取键值行。
- **第 31 行**　`if len(rows) != len(truth) or not rows:`
  检查是否缺行、多行、空结果。
- **第 32 行**　`raise ValueError('Missing or extra samples')`
  数量不符时立即报告。
- **第 33 行**　`errors = []`
  准备存全程误差。
- **第 34 行**　`outage = []`
  准备存断测段误差。
- **第 35 行**　`for ref, row in zip(truth, rows):`
  zip 按两份列表中的位置配对，前面已检查等长。
- **第 36 行**　`t = float(row['t'])`
  将估计时间从字符串转为浮点数。
- **第 37 行**　`error = float(row['estimate']) - float(ref['truth'])`
  取估计减真值，保留误差方向。
- **第 38 行**　`if t != float(ref['t']) or not math.isfinite(error):`
  检查时间对齐和误差有限。
- **第 39 行**　`raise ValueError('Timestamp mismatch or non-finite error')`
  异常时停止，避免输出错误评分。
- **第 40 行**　`errors.append(error)`
  记录每条有效误差。
- **第 41 行**　`if 20 <= t < 30:`
  单独筛取缺测段。
- **第 42 行**　`outage.append(error)`
  保存缺测期间的误差。
- **第 43 行**　`def rmse(values):`
  定义可复用的 RMSE 计算。
- **第 44 行**　`return math.sqrt(sum(e * e for e in values) / len(values))`
  平方、求平均再开根号，单位仍是米。
- **第 45 行**　`print(f'n={len(errors)} RMSE={rmse(errors):.3f} m  outage_RMSE={rmse(outage):.3f} m  final_error={errors[-1]:+.3f} m')`
  打印样本数、两个 RMSE 和末样本有符号误差。

## Git 逐行操作

在 me 的 metrics 分支补齐实际指标。

- `git add metrics.md`  
  暂存含两个 RMSE 对照的笔记
- `git commit -m "比较全程和中断误差"`  
  保存评分
- `git log --oneline master..metrics`  
  只看 metrics 有而 master 没有的提交

[[Git与ROS联合实验|查看练习仓库的结构与同步流程]]
