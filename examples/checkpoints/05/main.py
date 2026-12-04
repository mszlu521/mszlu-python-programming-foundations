from __future__ import annotations

import unicodedata
from typing import Any

MAX_TASKS = 500
MAX_TITLE_LENGTH = 120
MAX_TASK_ID = (1 << 63) - 1


def normalize_title(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("title must be text")
    title = value.strip()
    if not title or len(title) > MAX_TITLE_LENGTH:
        raise ValueError(f"title must contain 1 to {MAX_TITLE_LENGTH} characters")
    if any(unicodedata.category(character) in {"Cc", "Cs"} for character in title):
        raise ValueError("title cannot contain control characters or invalid Unicode")
    return title


def validate_tasks(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list) or len(value) > MAX_TASKS:
        raise ValueError("task data must be a list with at most 500 items")
    seen: set[int] = set()
    tasks = []
    for item in value:
        if not isinstance(item, dict) or set(item) != {"id", "title", "done"}:
            raise ValueError("task record has an invalid shape")
        task_id, title, done = item["id"], item["title"], item["done"]
        if type(task_id) is not int or not 1 <= task_id <= MAX_TASK_ID or task_id in seen:
            raise ValueError("task IDs must be unique positive 64-bit integers")
        if not isinstance(title, str) or normalize_title(title) != title or type(done) is not bool:
            raise ValueError("task fields have invalid values")
        seen.add(task_id)
        tasks.append({"id": task_id, "title": title, "done": done})
    return tasks


def add_task(tasks: list[dict[str, Any]], title: str) -> dict[str, Any]:
    normalized = normalize_title(title)
    if len(tasks) >= MAX_TASKS:
        raise ValueError("task list is full")
    next_id = max((item["id"] for item in tasks), default=0) + 1
    if next_id > MAX_TASK_ID:
        raise ValueError("task ID limit reached")
    task = {"id": next_id, "title": normalized, "done": False}
    tasks.append(task)
    return task


def mark_done(tasks: list[dict[str, Any]], task_id: int) -> bool:
    for task in tasks:
        if task["id"] == task_id:
            task["done"] = True
            return True
    return False


def delete_task(tasks: list[dict[str, Any]], task_id: int) -> bool:
    for index, task in enumerate(tasks):
        if task["id"] == task_id:
            del tasks[index]
            return True
    return False

def run():
    tasks = validate_tasks([{"id": 1, "title": "运行第一段 Python 程序", "done": True}])
    created = add_task(tasks, "  学会函数返回值  ")
    print("新增：", created)
    mark_done(tasks, 2)
    delete_task(tasks, 1)
    print("当前任务：", tasks)


if __name__ == "__main__":
    run()
