---
title: "实验 17 用 Git 管理自己的改动并整理面试材料"
tags:
  - ros2/humble
  - ros2/实验
---

# 实验 17 用 Git 管理自己的改动并整理面试材料

[[从这里开始#17 用 Git 管理自己的改动并整理面试材料|返回本节清单]]

## 从哪里开始

每个新开的 Ubuntu 标签页先执行 `source /opt/ros/humble/setup.bash`。 完成实验 14，保留 fused.csv。Git 练习使用独立目录。

## 按行执行与理解

### 第 1 条 · 终端 A

```bash
mkdir -p ~/定位练习/git-lab
```

创建单独的本地 Git 实习目录，首次练习时使用空目录。

### 第 2 条 · 终端 A

```bash
cd ~/定位练习/git-lab
```

让接下来的 Git 命令只作用于这一份副本。

### 第 3 条 · 终端 A

```bash
cp -r /mnt/d/Project/Linux/ROS入门/examples/ros2_ws/src/localization_lab .
```

递归复制定位包，末尾的点表示当前目录。

### 第 4 条 · 终端 A

```bash
git init
```

创建本地 Git 元数据。若提交提示身份缺失，按详解中的 git config 补本仓库名称和邮箱。

### 第 5 条 · 终端 A

```bash
git add localization_lab
```

将复制进来的定位包加入暂存区。

### 第 6 条 · 终端 A

```bash
git commit -m "Add reproducible localization baseline"
```

把暂存区写入第一份可复现的提交。

### 第 7 条 · 终端 A

```bash
git switch -c metrics
```

新建并切换指标分支。接下来在副本内给评分加最大绝对误差。

### 第 8 条 · 终端 A

```bash
python3 localization_lab/scripts/experiment.py score ../run42 ../run42/fused.csv
```

运行修改后的脚本；两个 .. 都指上级定位练习目录。

### 第 9 条 · 终端 A

```bash
git diff
```

检查尚未暂存的更改，确认新增公式及输出字段。在 Git 联合仓库的 metrics 分支继续整理实验记录时，先确认仓库根。

## 知道自己做对了

git diff 显示你的代码改动；同一输入下原指标与新指标能一起打印。

> [!warning] 卡住时先看这里
> 若 Git 不知道作者身份，只在本练习仓库配置 user.name 和 user.email 后重试。

## 数据怎么走

在 score 的 errors 列表填满后，用 max(abs(e) for e in errors) 单独计算最大绝对误差；用变量保存，再拼到结果字符串。用同一 CSV 确认新指标没有改变原有 RMSE。

## 原理补充与自测

**边做边读**　git init 在练习副本建立版本库，add 选择下次要保存的改动，commit 保存快照，switch -c 从这个快照建立自己的实验分支。

**观察任务**　先用 git status 看哪些文件变了，git diff 看未暂存的行。给评分函数增加 max(abs(e) for e in errors)，用同一 CSV 对照新增指标和旧指标。

**自测与答案**　怎样让面试官复现结果？写下提交号、输入种子、gain、运行命令与指标单位，并附一个参数变差的例子，解释数据中实际发生的变化。

用独立练习目录建立本地基线。以下 Git 提交由你在自己的仓库中执行。如 Git 提示缺少身份，在该仓库设置自己的 user.name 和 user.email。

修改副本里的评分脚本，新增「最大绝对位置误差」。直接运行 `python3 localization_lab/scripts/experiment.py score ../run42 ../run42/fused.csv` 验证，使用 `git diff` 检查修改，再提交。面试时打开差异，解释为什么最大误差能补充 RMSE。

**作品集验收**　用半页记录你的代码改动、种子与参数、三组独立数据结果、一条失败案例。复盘时回答三个问题：为什么基线会漂移？断测期间哪些数据还能用？如果换成二维运动，还要处理哪些姿态和坐标系问题？简历里分别注明教程给出的实现和你独立增加的部分，指标写明是仿真结果。

## 源码逐行说明

本节只编辑 `~/定位练习/git-lab/localization_lab/scripts/experiment.py`。在 `score()` 中找到第 45 行的原有 `print(...)`，保留它，在下方追加这两行。缩进保持四个空格，和原来的 `print` 对齐。

```python
    max_error = max(abs(error) for error in errors)
    print(f'max_abs_error={max_error:.3f} m')
```

1. `errors` 已经收集当次实验每个样本的有符号误差。遍历后用 `abs(error)` 统一转成误差大小，再用 `max(...)` 取最大的一项。如果误差为 −0.4、0.2、0.1 米，最大绝对误差就是 0.4 米。
2. 用 `f'...'` 把数值放进输出字符串。格式 `:.3f` 表示保留三位小数，末尾 `m` 表示米。再运行第 8 条命令，对比原有 RMSE 和新增的最大误差。

若这个独立仓库缺少作者身份，在该目录分别运行 `git config user.name "ROS Learner"` 和 `git config user.email learner@example.invalid`，再重试基线提交。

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

源码练习用独立的 `git-lab` 副本。以下合并要切回 `$LAB/me`，合并的是实验 13～16 的记录分支。

- `git switch master`  
  回到 me 主分支，前面的指标分支仍在
- `git merge --no-ff metrics -m "合入定位实验记录"`  
  整合指标练习并保留合并节点
- `git log --graph --oneline --all -8`  
  用树形看两条历史

[[Git与ROS联合实验|查看练习仓库的结构与同步流程]]
