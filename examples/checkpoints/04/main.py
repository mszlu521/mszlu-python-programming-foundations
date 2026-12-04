"""第四课：把统计和新增行为放进函数。"""


def count_pending(tasks):
    count = 0
    for task in tasks:
        if not task["done"]:
            count += 1
    return count


def normalize_title(value):
    if not isinstance(value, str):
        raise ValueError("标题必须是文本")
    title = value.strip()
    if not title:
        raise ValueError("标题不能为空")
    return title


def add_task(tasks, title):
    normalized = normalize_title(title)
    next_id = 1
    for task in tasks:
        if task["id"] >= next_id:
            next_id = task["id"] + 1
    task = {"id": next_id, "title": normalized, "done": False}
    tasks.append(task)
    return task


def run():
    tasks = [{"id": 1, "title": "运行第一段 Python 程序", "done": True}]
    created = add_task(tasks, "  学会函数返回值  ")
    print("新增：", created)
    print("待办数量：", count_pending(tasks))


if __name__ == "__main__":
    run()
