# 用一个 ROS 收发包学 Git

你的 D 盘教学目录已经是 Git 仓库，本机分支为 master，远端 origin 指向 [Yanzr/Ros_Practice](https://github.com/Yanzr/Ros_Practice)。打开 Ubuntu，在同一个标签页按顺序练习。第一站查看原仓库，从第二站起用独立副本，连 push、pull 和冲突都可以在本机练。

## 实验 1 后：认出自己在哪里

```bash
cd /mnt/d/Project/Linux/ROS入门
pwd
git status --short --branch
git remote -v
git log -3 --oneline
```

pwd 看文件夹，status 看当前分支与尚未提交的文件。输出中的 ?? 表示 Git 尚未跟踪该文件，M 表示已有文件被修改。log 只显示已经提交的历史。编辑器里的“保存”只写入磁盘，commit 才让这个版本出现在历史中。

## 实验 2 后：给刚创建的功能包保存第一个版本

下面建立一个新的练习目录。记下第一条 echo 输出的位置，今后可以 cd 回来。origin.git 是本地模拟服务器，me 和 peer 将扮演两位开发者。

```bash
LAB=$(mktemp -d ~/ros-git-XXXXXX)
echo "$LAB"
git init --bare -b master "$LAB/origin.git"
git init -b master "$LAB/me"
cd "$LAB/me"
git config user.name "ROS Learner"
git config user.email learner@example.invalid
mkdir src
cp -r /mnt/d/Project/Linux/ROS入门/examples/ros2_ws/src/chatter_lab src/
printf '/build/\n/install/\n/log/\n' > .gitignore
git add .gitignore src/chatter_lab
git diff --cached --stat
git commit -m "建立 ROS 收发包基线"
git remote add origin "$LAB/origin.git"
git push -u origin master
```

这里用已有代码模拟“刚写好第一版”。add 把选中的内容放入暂存区，diff --cached 检查即将存什么，commit 保存到本地，push 才把提交送到远端。-u 记住本地分支对应哪个远端分支。构建生成的三个目录可以重建，已列入忽略规则。

## 自建收发包后：在分支改发送频率，用 ROS 验证

```bash
git switch -c slower-talker
sed -i 's/seconds(1)/seconds(2)/' src/chatter_lab/src/talker.cpp
git diff
source /opt/ros/humble/setup.bash
colcon build --packages-select chatter_lab
source install/setup.bash
ros2 pkg prefix chatter_lab
ros2 run chatter_lab talker
```

prefix 应指向此次练习的 me/install。另开 Ubuntu 终端加载 Humble，执行 `ros2 topic hz /lab_chatter`。只保留一个发送者，观察几条消息，预计约 0.5 Hz。两个终端各按 Ctrl+C。回到原终端保存并合并。

```bash
git add src/chatter_lab/src/talker.cpp
git commit -m "把发送周期改为两秒"
git switch master
git merge --no-ff slower-talker -m "合入已测量的发送周期"
git log --graph --oneline --all -5
git push
```

merge 把指定分支的提交合进**当前分支**。先 switch master 决定接收方。切换分支会更新受跟踪的源码；以后切回不同版本运行 C++ 程序前，应重新构建。

## 实验 5 后：另一位同学提交了录包说明，练习 fetch 和 pull

```bash
git clone "$LAB/origin.git" "$LAB/peer"
cd "$LAB/peer"
git config user.name "ROS Partner"
git config user.email partner@example.invalid
echo '录制 /turtle1/cmd_vel 后先看消息数。' > bag-notes.md
git add bag-notes.md
git commit -m "补充录包检查方法"
git push
cd "$LAB/me"
git fetch origin
git log --oneline HEAD..origin/master
git diff HEAD origin/master -- bag-notes.md
git pull --ff-only
cat bag-notes.md
```

fetch 后，本机已经知道远端的新提交，当前目录还没有那份笔记。pull --ff-only 在本地没有分叉时让当前分支前进到新版本。问：如果同学只 commit 没 push，我能拉到吗？不能，提交还在同学的副本里。

## 实验 9 后：处理一次真实的同一行冲突

先在 me 修改刚才同步的第一行，然后让 peer 从同一起点修改同一行。

```bash
echo '录制后先检查话题类型。' > bag-notes.md
git add bag-notes.md
git commit -m "记录接口检查"
cd "$LAB/peer"
echo '录制后先检查持续时间。' > bag-notes.md
git add bag-notes.md
git commit -m "记录时长检查"
git push
cd "$LAB/me"
git fetch origin
git merge origin/master
git status --short
cat bag-notes.md
```

预期看到 CONFLICT 和 UU。文件中的 HEAD 一侧是自己的文字，另一侧来自 origin/master。这个文件只有一行，两种检查都值得留下。用下面的完整句子替换冲突内容，再完成合并。

```bash
echo '录制后检查话题类型、消息数与持续时间。' > bag-notes.md
git add bag-notes.md
git diff --cached
git commit -m "合并双方的录包检查说明"
git push
git log --graph --oneline --all -8
```

若还没决定保留哪段，可在冲突期间用 `git merge --abort` 回到此次合并之前。重新运行 merge 即可再练一次。

## 实验 13～26：把 Git 用在自己的实验上

| 做到哪里 | 在练习仓库 me 中做什么 | 如何验收 |
|---|---|---|
| 定位与评分 | 从 master 建 metrics 分支，把实验 15 的种子、gain、两组 RMSE 写入 metrics.md，检查差异后 add、commit | 用 git show HEAD 看这次比较是否包含单位与输入条件 |
| SLAM 建图 | 合回 master，再建 mapping 分支。在 mapping.md 记录地图宽高、分辨率和获取它们的命令 | 用 git diff master...mapping 对照本次新增的记录 |
| 机械臂或 Nav2 | 合回 master，在新分支记录目标、参考系、实际输出和一次失败原因 | 请“同学”在 peer 中 pull，照记录复现；返回 me 查 git status |

## 迁移到自己的 GitHub 仓库

先在 D 盘原仓库运行 `git remote -v` 核对地址，再用 `git fetch origin` 和 `git status -sb` 看本地状态。要分享某个 ROS 实验，可在原仓库用 `git switch -c study/chatter-frequency` 创建主题分支，按上面的步骤编辑、测试，只 add 本次想公开的文件，检查 `git diff --cached` 后提交。准备分享时执行 `git push -u origin study/chatter-frequency`，再到 GitHub 比较该分支与 master，创建 Pull Request。网页合并后，本地切回 master 并运行 `git pull --ff-only`。若提示历史已分叉，先 fetch、看提交图，按冲突练习理解双方改动。

想从其他电脑获取已发布的版本，可在新目录运行 `git clone https://github.com/Yanzr/Ros_Practice.git`。clone 取得远端已经收到的提交，本机尚未提交或推送的讲义和代码只存在于当前电脑。
