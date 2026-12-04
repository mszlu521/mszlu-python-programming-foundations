"""第三课：用列表和字典按编号查找任务。"""

tasks = [
    {"id": 1, "title": "运行第一段 Python 程序", "done": True},
    {"id": 2, "title": "练习条件和循环", "done": False},
]
target_id = 2
found = None
for task in tasks:
    if task["id"] == target_id:
        found = task
        break
if found is None:
    print("没有找到任务")
else:
    print("找到：", found["title"])
