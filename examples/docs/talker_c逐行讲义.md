# 用 VS Code 阅读和运行 talker_c.c

对应源码是 [talker_c.c](../ros2_ws/src/chatter_lab/src/talker_c.c)。建议左边打开源码，右边打开这篇讲义，按行号对照。

## 1. 从 VS Code 进入 WSL Ubuntu

你在 `PS D:\Project\Linux\ROS入门>` 运行 `code .` 后马上看到下一个提示符，这是正常的。PowerShell 把当前目录交给 VS Code 打开后就会继续等待命令。从截图这个 PowerShell 提示符启动的 `code .` 本身没有指定 WSL，须看 VS Code 左下角确认当前窗口连接到哪里。

1. 在 Windows VS Code 的扩展页安装微软 **WSL** 扩展。
2. 如果已经在 Windows 窗口打开了 `D:\Project\Linux\ROS入门`，按 Ctrl+Shift+P，执行 **WSL: Reopen Folder in WSL**。也可以打开 Ubuntu 22.04 终端，执行下面两行。
3. 确认左下角显示 **WSL: Ubuntu-22.04**。如果微软 **C/C++** 扩展显示「在 WSL 中安装」，点它，然后重新打开 C 文件。

```bash
cd /mnt/d/Project/Linux/ROS入门
code .
```

在这个窗口打开集成终端，运行 `pwd` 应看到 Linux 路径。项目的 [.vscode 配置](../../.vscode/c_cpp_properties.json) 使用 Ubuntu 的 `/usr/bin/gcc` 和工作空间的编译数据库。截图的 C/C++(1696) 来自编辑器的头文件查找。连 `stdbool.h` 和 `chrono` 一起标红时，先检查工具链运行环境。若启用 WSL 后编译数据库缺失，可在 Ubuntu 终端重新生成：

```bash
cd /mnt/d/Project/Linux/ROS入门/examples/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select chatter_lab --cmake-args -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
ls build/chatter_lab/compile_commands.json
```

这份文件记录了编译器、源文件以及实际传给编译器的头文件搜索参数。仍有红线时，可以执行 **C/C++: Log Diagnostics**，核对编译器和编译数据库的路径。[微软 VS Code WSL 文档](https://code.visualstudio.com/docs/remote/wsl)

## 2. ros2 run 到底执行哪个文件？

```bash
source /mnt/d/Project/Linux/ROS入门/examples/ros2_ws/install/setup.bash
ros2 pkg prefix chatter_lab
ros2 pkg executables chatter_lab
ros2 run chatter_lab talker_c
```

包名是 `chatter_lab`，程序名是 `talker_c`。在[构建配置](../ros2_ws/src/chatter_lab/CMakeLists.txt) 中，`add_executable(talker_c src/talker_c.c)` 定义了可执行目标，`ament_target_dependencies` 给它配置依赖，`install(TARGETS … DESTINATION lib/${PROJECT_NAME})` 将产物装进包的程序目录。你用的默认布局下，实际文件为 `install/chatter_lab/lib/chatter_lab/talker_c`。

`source` 让当前终端能找到这一份包。随后 `ros2 run` 从包的安装目录找到可执行文件，启动一个 Ubuntu 进程。操作系统加载程序和动态库，C 运行时进入 `main(argc, argv)`。这个过程直接使用上次构建的程序。改完 C 源码后需重新构建，再重启发送端。

```bash
file "$(ros2 pkg prefix chatter_lab)/lib/chatter_lab/talker_c"
```

输出中的 ELF 表示它是 Linux 可执行文件。另开一个已加载工作空间的 Ubuntu 终端，运行 `ros2 run chatter_lab listener_c` 或 `ros2 topic echo /lab_chatter --once` 验证消息。

## 3. 第 1～12 行 · 宏与头文件

**POSIX** 是一组操作系统接口规范。你可以把它和 C 标准库分开理解。C 标准规定了 `printf` 等接口，POSIX 进一步规定了进程、信号、文件和计时等接口的用法。本例用到的 `nanosleep()` 是 POSIX 接口。代码在包含任何系统头文件之前定义 `_POSIX_C_SOURCE 200809L`，让 Ubuntu 的系统头文件公开相应版本的 POSIX 声明。它影响编译时可见的声明。

| 行 | 写法 | 本程序用到的内容 |
|---|---|---|
| 2 | `<stdbool.h>` | `bool`、`true`、`false`，用来记录各项资源是否初始化成功 |
| 3 | `<signal.h>` | `signal`、`SIGINT`、`SIGTERM`、`sig_atomic_t` |
| 4 | `<stdio.h>` | `printf`、`snprintf`、`fprintf`、`fflush` 和标准输出、错误流 |
| 5 | `<time.h>` | `struct timespec` 和这里启用的 `nanosleep` 声明 |
| 7 | `<rcl/error_handling.h>` | 获取 ROS C API 的错误描述 |
| 8 | `<rcl/rcl.h>` | ROS 2 的 C 接口，包括上下文、节点、发布者及其操作 |
| 9 | `<rosidl_runtime_c/string_functions.h>` | 给 ROS 的 C 字符串赋值 |
| 10 | `<std_msgs/msg/detail/string__functions.h>` | 消息的初始化和释放函数 |
| 11 | `<std_msgs/msg/string.h>` | `std_msgs__msg__String` 消息类型 |
| 12 | `<std_msgs/msg/detail/string__type_support.h>` | String 消息的 C 类型支持声明，供通信层使用 |

`#include` 让编译器看到类型和函数声明。ROS 函数的实现由构建规则配置的库提供。找不到头文件属于编译前端的问题，看到声明却找不到实现则通常是链接问题。[POSIX nanosleep 规范](https://pubs.opengroup.org/onlinepubs/9699919799/functions/nanosleep.html)

## 4. 第 14～25 行 · 按 Ctrl+C 时发生什么？

`signal(SIGINT, stop)` 将 `stop` 注册为 SIGINT 的处理函数。这里传的是函数地址，C 看到 `stop` 就能把它作为函数指针使用。终端按 Ctrl+C 时，会向前台进程组发送 SIGINT。进程收到后，系统会调用形如 `void stop(int signal_number)` 的处理函数。下一行还把 SIGTERM 交给同一个函数处理。

`signal_number` 是系统传入的信号编号。这个函数对两种信号做相同操作，所以写 `(void)signal_number;` 表明参数有意不用，也能避免未使用参数的编译警告。它在这里没有需要保留的运算结果。

`running` 初始为 1。信号处理函数把它设为 0。主循环在检查 `while (running)` 时退出，随后走正常清理。文件作用域下的 `static` 将这个变量限制在当前源文件。 `volatile` 让循环重新读取标志，`sig_atomic_t` 是 C 提供的适合在信号处理函数中设置标志的类型。这里把清理工作留给主流程，处理函数只更新标志。

## 5. 第 26～32 行 · 七个变量一对一

C 声明可以按「类型、变量名、初始值」来读。后面的初始化函数接收 `&对象`，就像用 C 函数 `init(&obj)` 通过指针填写结构体。ROS 的“零初始化”函数给出 API 规定的空句柄，后续仍需调用对应的 init；“默认配置”函数则返回一份可以交给 init 的选项。

| 行 | 源码 | 它是什么 | 后续在哪用 |
|---|---|---|---|
| 26 | `rcl_allocator_t allocator = rcl_get_default_allocator();` | 默认内存分配器。结构体记录分配、释放等操作，类似把一组 malloc/free 风格的函数交给库 | 第 37 行传给 `rcl_init_options_init` |
| 27 | `rcl_init_options_t options = rcl_get_zero_initialized_init_options();` | 全局初始化选项的空句柄 | 第 37 行填充，第 41 行交给 `rcl_init`，第 95 行释放 |
| 28 | `rcl_context_t context = rcl_get_zero_initialized_context();` | ROS 运行上下文的空句柄，稍后保存这个进程使用的一套 ROS 运行状态 | 第 41 行初始化，第 45 行用于建节点，最后 shutdown 和 fini |
| 29 | `rcl_node_t node = rcl_get_zero_initialized_node();` | 节点的空句柄 | 第 45 行创建 `lab_talker_c`，第 50 行关联发布者，第 84 行释放 |
| 30 | `rcl_node_options_t node_options = rcl_node_get_default_options();` | 节点用的默认配置，独立于第 27 行的上下文初始化选项 | 第 45 行通过 `&node_options` 传给节点初始化 |
| 31 | `rcl_publisher_t endpoint = rcl_get_zero_initialized_publisher();` | 发布端点的空句柄。节点可以拥有多个发布或订阅端点，本例只创建一个发布端点 | 第 50 行创建，第 65 行发送，第 81 行释放 |
| 32 | `rcl_publisher_options_t endpoint_options = rcl_publisher_get_default_options();` | 发布者的默认设置，包括 QoS 等通信选项 | 第 52 行随话题名传给 `rcl_publisher_init` |

## 6. 第 33～59 行 · 把空句柄初始化成能工作的对象

1. 第 33～36 行声明消息和状态标记。默认返回状态为 1。每成功初始化一项，就记录对应的 `*_ready`。
2. 第 37～44 行先设置初始化选项，再用 `rcl_init` 初始化 ROS 上下文。 `argc` 是参数个数，`argv` 是参数字符串数组，ROS 可以从中处理自身参数。这里的类型转换把参数以只读形式交给 API。
3. 第 45～48 行创建节点。 `lab_talker_c` 是节点名，空字符串是命名空间参数，这个例子最终在根命名空间运行，完整名为 `/lab_talker_c`。
4. 第 50～55 行创建发布者。传入节点、消息类型支持、话题名和发布选项。 `ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, String)` 提供这个接口类型的支持句柄，让通信层能处理 String。根命名空间下，`lab_chatter` 解析为 `/lab_chatter`。
5. 第 56～59 行初始化存放数据的消息。发布者是发送端口，`message` 是每次经这个端口发出去的数据。

## 7. 第 60～72 行 · 一条消息怎么产生？

- `count` 从 0 开始。 `snprintf(text, sizeof(text), "Hello from C: %lu", count++)` 先用当前编号格式化字符串，再把编号加一。 `sizeof(text)` 提供 96 字节的缓冲区大小。
- `rosidl_runtime_c__String__assign(&message.data, text)` 把文本复制到消息的 ROS 字符串中。 `||` 会短路，所以赋值失败时不会接着发布。
- `rcl_publish(&endpoint, &message, NULL)` 用已初始化的发布者发送消息。最后的 `NULL` 表示没有传入发布调用的额外分配对象。返回成功代表发布调用成功。要确认某个接收端收到，去看该接收端的输出。
- `message.data.data` 的前一个 `data` 是消息里的 ROS 字符串字段，后一个是字符串结构体里的字符缓冲区指针。 `printf` 用它打印发送内容，`fflush(stdout)` 立即刷新输出缓冲。
- `&(struct timespec){.tv_sec = 1}` 构造一个临时结构体并取地址，未写出的 `tv_nsec` 初始化为 0。 `nanosleep` 请求休眠一秒，第二个参数 `NULL` 表示不保存被信号打断后的剩余时间。发消息和打印也耗时，所以这是约一秒一条。

## 8. 第 74～99 行 · 为什么使用 cleanup？

`goto cleanup` 把各处失败统一引到退出代码。正常离开循环时先把 `status` 设为 0，再进入同一段清理。 `if (status)` 在失败时打印 ROS 错误描述。之后根据标记释放消息、发布者、节点、上下文和初始化选项。发布者依赖节点，节点依赖上下文，所以要先清理发布者再清理节点。上下文先关闭再释放。清理失败也会返回非零退出码。

动手验证时，可以把发送周期的 `.tv_sec = 1` 改成 `.tv_sec = 2`。停止旧的发送端，重新构建并启动，再用 `ros2 topic hz /lab_chatter` 比较前后频率。用 `ros2 node info /lab_talker_c` 查这个节点，用 `ros2 topic info /lab_chatter -v` 查这条话题上的发送端和接收端。
