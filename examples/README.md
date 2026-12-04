# Python 编程基础项目：本机运行与完成检查

本项目面向第一次写程序的学习者。只需要 Python 3.11+ 和终端；源码与测试只使用 Python 标准库，不联网、不访问数据库、不需要 API 密钥。课程示例已在 Windows 11/amd64、Python 3.13.1，以及 Ubuntu 22.04.5/WSL2、x86_64、Python 3.11.15 上运行。macOS 请按 [PLATFORM_COMMANDS.md](PLATFORM_COMMANDS.md) 中的命令练习，并以本机输出为准。

## 从新目录开始

第一次学编程，请跟随八篇正文建立自己的 `learner/main.py`，逐课增加功能；完整接续步骤见 [checkpoints/README.md](checkpoints/README.md)。下文的根目录命令用于运行最终版本。早期检查点尚未实现所有命令，不运行最终版测试。

如果还没有 Python，请先阅读 [PLATFORM_COMMANDS.md 的安装步骤](PLATFORM_COMMANDS.md#安装-python首次学习时)。课程不要求安装第三方包；只需要 Python 解释器和终端。

将下载的源码 ZIP 解压到一个新目录。解压后该目录应直接包含 `main.py`、`test_main.py`、`README.md` 和 `PLATFORM_COMMANDS.md`；打开该目录后确认解释器版本：

Windows PowerShell：

```powershell
py -3 --version
```

macOS / Linux（bash 或 zsh）：

```sh
python3 --version
```

示例环境输出 `Python 3.13.1`；其他环境的具体版本会不同，但必须不低于 3.11。

```text
Python 3.13.1
```

运行完整离线测试：

Windows PowerShell：

```powershell
py -3 -m unittest -v
```

macOS / Linux（bash 或 zsh）：

```sh
python3 -m unittest -v
```

测试不读取当前目录的任务数据文件，所有写入都放在操作系统临时目录中。通过时应看到 `Ran 17 tests` 和 `OK`。

## 实际使用

查看命令帮助：

Windows PowerShell：

```powershell
py -3 main.py --help
```

macOS / Linux（bash 或 zsh）：

```sh
python3 main.py --help
```

先指定练习用数据文件，再依次使用子命令：

Windows PowerShell：

```powershell
py -3 main.py --data .\practice.json add "读完函数章节"
py -3 main.py --data .\practice.json add "完成 Agent 练习"
py -3 main.py --data .\practice.json done 1
py -3 main.py --data .\practice.json search AGENT
py -3 main.py --data .\practice.json summary
py -3 main.py --data .\practice.json list
py -3 main.py --data .\practice.json delete 2
py -3 main.py --data .\practice.json list
```

macOS / Linux（bash 或 zsh）：

```sh
python3 main.py --data ./practice.json add "读完函数章节"
python3 main.py --data ./practice.json add "完成 Agent 练习"
python3 main.py --data ./practice.json done 1
python3 main.py --data ./practice.json search AGENT
python3 main.py --data ./practice.json summary
python3 main.py --data ./practice.json list
python3 main.py --data ./practice.json delete 2
python3 main.py --data ./practice.json list
```

前六条命令依次包含 `已添加 #1`、`已添加 #2`、`已完成任务 #1`、`#2 完成 Agent 练习`、`共 2 项，完成 1 项，待办 1 项`；第一次 `list` 显示两条任务。删除第二条后应看到 `已删除任务 #2`，最后一次 `list` 只显示已完成的 `#1`。这一步也验证删除按任务编号生效，没有误删其他记录。

## 文件位置、备份和恢复

不传 `--data` 时，程序把 `study_tasks.json` 放在当前工作目录。建议练习时始终传入路径，避免在错误目录创建第二份数据。文件不存在时首次读取为空任务列表；损坏或不符合 schema 的文件会报错并保持原字节不变。

应用没有删除所有数据的命令。要开始一轮干净练习，改用新文件名，例如 `--data practice-02.json`；不要用覆盖空文件的方式重置有用数据。备份时先关闭正在运行的命令，再复制 JSON 文件；恢复时把备份复制到新的文件路径，先执行 `list` 检查，再继续修改。

## 常见问题

- `python` 命令不存在：安装 Python 3.13，并在新终端确认它位于 PATH；Windows 安装器可同时启用 PATH 选项。
- `can't open file 'main.py'`：终端当前目录不对。先进入解压后的项目目录，再运行命令。
- `unrecognized arguments`：全局选项 `--data` 要放在子命令前，例如 `main.py --data practice.json add ...`。
- 提示 JSON 无效：先复制损坏文件留作恢复证据；程序不会把它自动替换成空数据。
- 中文显示异常：用 UTF-8 终端，并避免通过不保留 UTF-8 的旧版命令行管道编辑文件。

## 项目边界

这是用于学习函数、数据结构、输入校验、CLI 和文件操作的单机项目。临时文件加 `os.replace` 可减少常见的半截写入，但没有跨进程锁、云同步、账号隔离、数据库事务、备份服务或生产部署能力。遇到多个用户、并发写入、远程 API 或长期保存需求时，应转到后续服务端课程，而不是扩展这份 JSON 文件工具来承担数据库职责。
