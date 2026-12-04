# 把八课写成同一个项目

这里每个编号目录里的 `main.py` 都是当课结束时的完整版本。自己的代码写在 `learner/main.py`，逐课修改；遇到问题时再与对应检查点比较。下载包根目录的 `main.py` 是第八课完成版，不要从第一课就把最终程序全部复制过去。

## 第一课：建立项目目录

先在解压后的课程目录内新建 `learner` 子目录，执行下面的命令。`learner` 应是新目录；若已存在，保留自己的文件，直接从上次进度继续。

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Path .\learner -ErrorAction Stop
Copy-Item .\checkpoints\01\main.py .\learner\main.py
Set-Location .\learner
py -3 main.py
```

macOS / Linux：

```sh
mkdir learner && cp checkpoints/01/main.py learner/main.py && cd learner
python3 main.py
```

也可以在编辑器中手动新建这两个路径，把第一课的项目代码写进去。下一课始终打开同一个 `learner/main.py`，按正文增加本课逻辑。保存后再运行；关闭终端不会保存交互会话，但写入文件的代码还在。

| 课次 | 参考文件 | 本课增加的能力 |
| --- | --- | --- |
| 1 | `01/main.py` | 显示一条任务的标题与完成状态 |
| 2 | `02/main.py` | 用循环展示多条任务并统计待办 |
| 3 | `03/main.py` | 给任务加 ID，按编号查找 |
| 4 | `04/main.py` | 将标题校验、新增与统计放进函数 |
| 5 | `05/main.py` | 严格校验数据，再新增、完成、删除 |
| 6 | `06/main.py` | 把任务读写到当前目录的 JSON，重启后继续读取 |
| 7 | `07/main.py` | 使用 add/list/done/delete 子命令 |
| 8 | `08/main.py` | 增加 search/summary/handoff 并运行测试 |

## 每课怎样继续

先运行上节留下的程序，再按本课逐段修改。`checkpoints/编号/main.py` 包含完整代码，可以直接打开阅读和比较；除了第七、八课，前面的文件没有子命令。第五课仍只处理内存数据；第六课才开始创建文件。第六、七课的任务文件被第八课继续读取，不需要清空或重新编号。

如果需要用参考文件恢复本课起点，先在编辑器中把自己的版本另存为 `main-before-编号.py`，再复制对应文件；不要直接覆盖唯一的练习成果。Windows 使用 `Copy-Item`，macOS/Linux 使用 `cp`；在 `learner` 目录中，参考文件的路径是 `../checkpoints/编号/main.py`。

第八课结束时，从下载包根目录把 `test_main.py`、`test_stage0_handoff.py`、`stage0-handoff.v1.json` 和 `exercises` 目录复制到 `learner`，再按正文运行测试。测试中的固定 JSON 用来检查字段约定，不会替代你自己导出的数据。完整测试只对第八课的代码运行；不把早期尚未实现的功能算作错误。
