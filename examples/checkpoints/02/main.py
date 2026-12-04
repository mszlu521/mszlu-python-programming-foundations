"""第二课：按完成状态遍历和统计任务。"""

tasks = [
    {"title": "运行第一段 Python 程序", "done": True},
    {"title": "练习条件和循环", "done": False},
]
pending_count = 0
for task in tasks:
    if task["done"]:
        print("完成：", task["title"])
    else:
        print("待办：", task["title"])
        pending_count += 1
print("待办数量：", pending_count)
