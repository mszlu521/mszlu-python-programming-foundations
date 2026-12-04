# Python 基础课程跨平台命令

本文中的项目命令适用于 Windows PowerShell、macOS 和 Linux。课程示例已在 Windows 11/amd64、Python 3.13.1，以及 Ubuntu 22.04.5/WSL2、x86_64、Python 3.11.15 上运行；macOS 和其他 Linux 发行版请按命令操作，并以本机输出为准。首次运行请记录操作系统、架构、Python 完整版本和命令输出。

## 安装 Python（首次学习时）

课程需要 Python 3.11 或更新版本。已经安装 Python 的读者直接跳到“进入项目并检查环境”。安装器和包管理器请从 Python 官方网站或操作系统的可信软件源获取；不要从不明链接下载可执行文件。

Windows：从 [Python 3.13.1 官方下载页](https://www.python.org/downloads/release/python-3131/) 选择适合本机架构的 Windows installer（常见 Intel/AMD 电脑选择 64-bit）。安装第一屏勾选 **Add python.exe to PATH**，并保留 **Python Launcher**；若安装器显示自定义选项，确认 `py launcher` 已选中。安装完成后关闭并重新打开 PowerShell，运行：

```powershell
py -3 --version
```

如果 `py` 仍找不到，重新运行同一安装器，进入修改或修复选项，确认安装了 `py launcher`，然后重新打开 PowerShell。`python` 命令跳转 Microsoft Store 是另一种情况：在 Windows 设置的“应用执行别名”中关闭 Store 的 `python.exe` 别名，再检查 `python --version`。关闭该别名不会安装或修复 `py`。课程统一使用 `py -3`；使用较新的 Python 安装管理器时，也应先确认此命令能显示 3.11 或更新版本。

macOS：可从 Python 官方网站安装 macOS universal2 安装器，或使用 Homebrew：

```sh
brew install python@3.13
python3.13 --version
```

安装器和 Homebrew 任选其一。若系统没有 `brew`，先按 [Homebrew 官方安装说明](https://brew.sh/) 操作；也可以直接使用 Python 官方安装器。课程命令使用 `python3`，如果本机只有 `python3.13`，将后续命令中的 `python3` 替换为该命令。

Linux：Ubuntu 24.04 的默认 Python 是 3.12，可直接使用系统软件源：

```sh
sudo apt update
sudo apt install python3 python3-venv
python3 --version
```

Ubuntu 22.04 的默认 Python 是 3.10，执行上面的安装命令不能满足本课要求。已有 3.11+ 时使用它；尚未安装时，可以在 Ubuntu 22.04 中从 [Python 官方源码](https://www.python.org/downloads/release/python-3131/) 单独安装 3.13.1。以下操作在个人目录中新建 `course-python-build`，需要系统包安装权限和联网；若目录已存在，换一个新名称。不要删除或替换 `/usr/bin/python3`。

```sh
sudo apt update
sudo apt install build-essential curl xz-utils libssl-dev zlib1g-dev libbz2-dev libreadline-dev libsqlite3-dev libffi-dev liblzma-dev
mkdir ~/course-python-build
cd ~/course-python-build
curl -fL https://www.python.org/ftp/python/3.13.1/Python-3.13.1.tar.xz -o Python-3.13.1.tar.xz
tar -xf Python-3.13.1.tar.xz
cd Python-3.13.1
./configure --prefix="$HOME/.local/course-python3.13" --with-ensurepip=install
make -j2
make install
"$HOME/.local/course-python3.13/bin/python3.13" --version
```

逐条执行，某条失败时先处理该错误，不继续后面的步骤。最后应显示 `Python 3.13.1`。此安装不修改系统 Python；后续命令中的 `python3` 要替换为 `"$HOME/.local/course-python3.13/bin/python3.13"`，并重新进入课程源码目录。编译可能需要几分钟。

Fedora 等发行版可使用对应的软件包管理器安装 `python3`，再确认版本至少为 3.11。

## 进入项目并检查环境

将源码包文件解压到一个新目录（例如 `python-foundations-source`）；该目录中应直接包含 `main.py` 和 `test_main.py`。从该目录运行命令。如果你在它的上一级目录，可按系统执行目录切换。

Windows PowerShell：

```powershell
Set-Location .\python-foundations-source
py -3 --version
```

macOS / Linux（bash 或 zsh）：

```sh
cd ./python-foundations-source
python3 --version
```

如果当前终端已经位于源码包解压后、直接包含 `main.py` 的目录，不需要再次执行目录切换命令。课程要求 Python 3.11 或更新版本。安装器和软件源的补丁版本可能不同；只要版本满足要求，课程源码无需修改。

## 运行自动化测试

Windows PowerShell：

```powershell
py -3 -m unittest -v
```

macOS / Linux（bash 或 zsh）：

```sh
python3 -m unittest -v
```

测试只使用标准库和操作系统临时目录，不会读取或覆盖练习数据文件。

## 运行命令行程序

Windows PowerShell：

```powershell
py -3 main.py --help
py -3 main.py --data .\practice.json add "读完函数章节"
py -3 main.py --data .\practice.json add "完成 Agent 练习"
py -3 main.py --data .\practice.json done 1
py -3 main.py --data .\practice.json search AGENT
py -3 main.py --data .\practice.json summary
py -3 main.py --data .\practice.json list
py -3 main.py --data .\practice.json delete 2
py -3 main.py --data .\practice.json list
py -3 main.py --data .\practice.json handoff --output .\stage0-handoff.json
```

macOS / Linux（bash 或 zsh）：

```sh
python3 main.py --help
python3 main.py --data ./practice.json add "读完函数章节"
python3 main.py --data ./practice.json add "完成 Agent 练习"
python3 main.py --data ./practice.json done 1
python3 main.py --data ./practice.json search AGENT
python3 main.py --data ./practice.json summary
python3 main.py --data ./practice.json list
python3 main.py --data ./practice.json delete 2
python3 main.py --data ./practice.json list
python3 main.py --data ./practice.json handoff --output ./stage0-handoff.json
```

第一次 `list` 应显示两条记录。执行 `delete 2` 应输出 `已删除任务 #2`，最后一次 `list` 只显示已完成的 `#1`；这确认删除操作没有移除其他任务。各命令的业务结果相同。`--data` 必须放在子命令之前；相对路径以当前工作目录为基准。

## Windows 的 Python 启动器

Windows 也可以使用 `python` 命令。若系统没有配置该命令，优先使用 Windows Python Launcher 的 `py -3`；macOS/Linux 示例使用 `python3`。可用相应平台命令的 `--version` 检查它启动的解释器，确保版本不低于 3.11。

## 边界与验证范围

示例已在 Windows 11/amd64、Python 3.13.1，以及 Ubuntu 22.04.5/WSL2、x86_64、Python 3.11.15 上运行。原生 macOS 尚未验证；macOS 和其他 Linux 发行版请以实际运行结果为准。相对路径和 Python 标准库不依赖特定 shell，但本声明不代表其他系统版本、CPU 架构或 Python 发行版的行为完全相同。
