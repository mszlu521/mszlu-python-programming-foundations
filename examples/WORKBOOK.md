# 为 Python 任务工具增加只读视图

本工作簿承接八篇基础课。随包的 `main.py` 和 `test_main.py` 是可复现基线：任务写入本机 JSON，命令包含 `add`、`list`、`done`、`delete`、`search` 和 `summary`。工作簿练习在源码副本中增加 `pending` 命令，不能覆盖基线文件，也不能把本地文件工具描述成数据库服务。

## 八节课分别完成什么

不要第一天就复制最终程序。每读完一节，留下一个能运行、能解释的结果：

| 课次 | 本节产物 | 自查问题 |
| --- | --- | --- |
| 1 | 解释器版本和一段打印学习任务标题的短程序 | 终端在什么目录？运行的是什么文件？ |
| 2 | 用循环统计两条完成、一条待办 | 把条件取反，哪个数字会错？ |
| 3 | 含中文标题的任务列表 | 字符串、列表、字典分别负责什么？ |
| 4 | 接收任务列表并返回结果的函数 | 参数、返回值和打印有什么区别？ |
| 5 | 新增、完成、删除任务的状态表 | 删除一条记录会不会重编号？ |
| 6 | 合法 JSON 和一份损坏 JSON 的读取记录 | 解析成功是否就代表字段合法？ |
| 7 | 在新文件中运行一次 CLI，并再次启动读取 | 路径相对哪个目录？失败时原文件如何保护？ |
| 8 | 十六项基线行为测试、六项扩展测试和一次失败修复 | 证据来自运行还是只来自预期样例？ |

## 先复现基线

解压到新目录；下面命令均在含 `main.py` 的目录运行。先运行基线测试，再进入源码副本做扩展。扩展检查放在 `exercises/test_pending.py`，不会被根目录默认 `unittest` 发现；这是为了避免尚未实现扩展时影响基线。

Windows PowerShell：

```powershell
py -3 --version
py -3 -m unittest -v test_main
```

macOS zsh / Linux bash：

```sh
python3 --version
python3 -m unittest -v test_main
```

这条命令只运行 `test_main.py`，预期 16 项通过。源码包从项目根目录运行不带模块名的 `python -m unittest -v` 时，还会发现 `test_stage0_handoff.py`，总数为 17 项；Windows 把启动器换成 `py -3`，macOS/Linux 用 `python3`。具体版本、文件操作和日常 CLI 命令见 `PLATFORM_COMMANDS.md`。示例已在 Windows 11/Python 3.13.1 与 Ubuntu 22.04.5/WSL2/Python 3.11.15 上运行；macOS 请以本机输出为准。

接下来用文件管理器把同一源码 ZIP 再解压到一个新的空目录，例如 `python-pending-practice`。确认该目录直接包含 `main.py`、`test_main.py` 和 `exercises/test_pending.py`，然后在这个新目录打开终端。以下扩展检查、代码修改和会话都在这个副本进行；不要覆盖第一次解压的源码或已有任务数据。若终端提示找不到 `exercises.test_pending`，先检查当前目录以及解压时是否保留了 `exercises` 子目录。

## 扩展契约

先为 `pending` 写测试，再实现命令：

- 不带参数时只输出 `done` 为 `false` 的任务，并保留原创建顺序和编号；
- 没有待办时输出 `还没有待办任务。`，退出码 0；
- 多余参数由 argparse 拒绝，写标准错误并退出 2；损坏 JSON 延续应用的 `错误：...` 标准输出与返回码 2；两类错误通道当前不同，不擅自统一；
- `pending` 是只读操作，执行前后文件字节必须一致；
- 返回列表中的字典也是副本，调用方修改结果不会改变传入任务；
- 原有十六项测试继续通过，扩展六项覆盖空结果、混合状态、顺序和副本、参数错误、缺失文件与损坏文件。

首次先运行以下扩展检查。Windows 用 `py -3 -m unittest -v exercises.test_pending`，macOS/Linux 用 `python3 -m unittest -v exercises.test_pending`。基线没有 `pending_tasks`，预期导入报错且退出非零。保存失败输出后再实现；不要删除失败测试。

先确认错误信息包含 `cannot import name 'pending_tasks'`。如果报 Python 命令不存在或找不到 `exercises.test_pending`，说明环境或目录尚未准备好，这不算验证了待实现的需求。

## 参考解答：三个修改点

先独立完成，再对照。只改副本的 `main.py`，保留测试原样。

### 1. 增加筛选函数

把函数放在 `make_parser` 之前。参数来自已经通过校验的任务列表；返回值通过字典复制隔离顶层记录。当前记录字段都是整数、字符串、布尔值，因此浅复制足够；未来有嵌套可变字段时要重新定义复制规则。

```python
def pending_tasks(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [task.copy() for task in tasks if not task["done"]]
```

### 2. 注册子命令

在 `make_parser` 的 `return parser` 前增加一行。没有 `add_argument`，所以 `pending extra` 会由现有解析器拒绝。

```python
    commands.add_parser("pending", help="仅列出待办任务")
```

### 3. 增加只读分支

在 `run` 的 `elif args.command == "done":` 前插入以下分支。沿用已有 `load_tasks`，不要额外读文件；没有任何 `save_tasks` 调用，所以查询不存在的文件也不会创建文件。

```python
        elif args.command == "pending":
            matches = pending_tasks(tasks)
            if not matches:
                print("还没有待办任务。")
            for task in matches:
                print(f"[ ] #{task['id']} {task['title']}")
```

扩展检查的六个测试方法给出了完整断言。`test_order_and_detached_records` 故意修改返回字典；只写 `return [task for task in tasks ...]` 会保留别名，这条测试应失败。字节比较不能只比较解析后的 JSON，因为偷偷重写格式也属于写操作。

## 从完整会话验证

为避免旧文件影响编号，使用操作系统临时目录。以下命令在实现之后执行。

Windows PowerShell：

```powershell
py -3 -m unittest -v test_main exercises.test_pending
if ($LASTEXITCODE -ne 0) { throw '测试未通过' }
$pendingPractice = Join-Path ([IO.Path]::GetTempPath()) ('python-pending-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $pendingPractice | Out-Null
$pendingData = Join-Path $pendingPractice 'tasks.json'
py -3 main.py --data $pendingData add '读课程'
py -3 main.py --data $pendingData add '复核接口'
py -3 main.py --data $pendingData done 1
py -3 main.py --data $pendingData pending
py -3 main.py --data $pendingData list
```

macOS zsh / Linux bash：

```sh
python3 -m unittest -v test_main exercises.test_pending || exit 1
pending_practice="$(mktemp -d)"
pending_data="$pending_practice/tasks.json"
python3 main.py --data "$pending_data" add '读课程'
python3 main.py --data "$pending_data" add '复核接口'
python3 main.py --data "$pending_data" done 1
python3 main.py --data "$pending_data" pending
python3 main.py --data "$pending_data" list
```

预期测试合计二十二项通过（`test_main.py` 的 16 项加上 `test_pending.py` 的 6 项）；`pending` 只有 `[ ] #2 复核接口`，普通 `list` 保留 `[x] #1 读课程` 与 `[ ] #2 复核接口`。每条 CLI 命令都是新进程；这验证了文件读取，不是内存保留。临时练习文件先保留用于复盘，确认路径后再按本机文件管理方式删除该练习目录。

## 完成检查与迁移

先在自己的系统完成，使用其他系统时重新保存运行记录，不要求初学者同时拥有三台机器。评分 20 分：契约 4 分，先失败测试 4 分，状态与顺序 4 分，只读边界 4 分，平台与运行记录 4 分。只贴参考输出不得分。另做迁移题：完成剩下任务后再次 `pending`，它应该输出什么？答案是空待办提示，原文件仍保留全部完成记录。

完成工作簿后，先学习 AI 工程师开发基本功，完成计算机基础课的阶段 1 入口实验，再按 `ROUTE_HANDOFF.md` 进入 Python HTTP 服务基础和 Python AI 应用基础。SQL/事务基础与售后业务 API 是可选的业务深化练习；身份归属、事务和重启恢复会在后续 AI 项目中继续学习。JSON 原子替换不提供多进程锁、账号隔离或云同步。
