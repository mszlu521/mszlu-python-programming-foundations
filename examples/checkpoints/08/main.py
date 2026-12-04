"""Local study-task CLI used by the Python foundations course."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import tempfile
import unicodedata
from typing import Any


MAX_TASKS = 500
MAX_TITLE_LENGTH = 120
MAX_DATA_BYTES = 256_000
MAX_TASK_ID = (1 << 63) - 1
HANDOFF_SCHEMA_VERSION = 1


def handoff_payload(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "schemaVersion": HANDOFF_SCHEMA_VERSION,
        "producer": {
            "course": "python-programming-foundations",
            "artifact": "study-task-list",
            "format": "json",
        },
        "consumer": {
            "course": "python-http-service-basics",
            "fixture": "fixtures/stage0-handoff.v1.json",
        },
        "taskContract": {
            "id": "positive unique integer",
            "titleMaxUnicodeCodePoints": MAX_TITLE_LENGTH,
            "stateField": "done",
            "stateType": "boolean",
        },
        "tasks": validate_tasks(tasks),
    }


def write_handoff(path: Path, tasks: list[dict[str, Any]]) -> None:
    payload = handoff_payload(tasks)
    path.parent.mkdir(parents=True, exist_ok=True)
    created = False
    try:
        with path.open("x", encoding="utf-8", newline="\n") as output:
            created = True
            json.dump(payload, output, ensure_ascii=False, indent=2)
            output.write("\n")
    except FileExistsError as error:
        raise ValueError("handoff output already exists; choose a new path") from error
    except OSError as error:
        if created:
            try:
                path.unlink()
            except OSError:
                pass
        raise ValueError("could not write handoff output") from error


def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("task data contains duplicate JSON keys")
        result[key] = value
    return result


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


def load_tasks(path: Path) -> list[dict[str, Any]]:
    try:
        with path.open("rb") as source:
            encoded = source.read(MAX_DATA_BYTES + 1)
    except FileNotFoundError:
        return []
    except OSError as error:
        raise ValueError("could not read task data") from error
    if len(encoded) > MAX_DATA_BYTES:
        raise ValueError("task data file exceeds the 256 KB limit")
    try:
        payload = json.loads(encoded.decode("utf-8"), object_pairs_hook=reject_duplicate_keys)
    except UnicodeDecodeError as error:
        raise ValueError("task data file must be UTF-8 text") from error
    except json.JSONDecodeError as error:
        raise ValueError("task data file is not valid JSON") from error
    except ValueError:
        raise
    return validate_tasks(payload)


def save_tasks(path: Path, tasks: list[dict[str, Any]]) -> None:
    validated = validate_tasks(tasks)
    encoded = (json.dumps(validated, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(encoded) > MAX_DATA_BYTES:
        raise ValueError("task data file exceeds the 256 KB limit")
    temporary_name = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile("wb", dir=path.parent, delete=False) as temporary:
            temporary_name = temporary.name
            temporary.write(encoded)
            temporary.flush()
            os.fsync(temporary.fileno())
        os.replace(temporary_name, path)
    except OSError as error:
        if temporary_name:
            try:
                os.unlink(temporary_name)
            except OSError:
                pass
        raise ValueError("could not save task data") from error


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


def search_tasks(tasks: list[dict[str, Any]], query: str) -> list[dict[str, Any]]:
    normalized_query = normalize_title(query).casefold()
    return [task for task in tasks if normalized_query in task["title"].casefold()]


def summarize_tasks(tasks: list[dict[str, Any]]) -> dict[str, int]:
    completed = sum(1 for task in tasks if task["done"])
    return {"total": len(tasks), "completed": completed, "pending": len(tasks) - completed}


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="管理保存在本机 JSON 文件中的学习任务")
    parser.add_argument("--data", type=Path, default=Path("study_tasks.json"), help="任务 JSON 文件路径")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="添加学习任务")
    add.add_argument("title")
    commands.add_parser("list", help="列出学习任务")
    done = commands.add_parser("done", help="标记任务完成")
    done.add_argument("id", type=int)
    delete = commands.add_parser("delete", help="删除任务")
    delete.add_argument("id", type=int)
    search = commands.add_parser("search", help="按标题查找任务")
    search.add_argument("query")
    commands.add_parser("summary", help="汇总任务完成情况")
    handoff = commands.add_parser("handoff", help="生成交给阶段 1 的版本化数据副本")
    handoff.add_argument("--output", type=Path, required=True, help="新的交接 JSON 文件路径")
    return parser


def run(argv: list[str] | None = None) -> int:
    args = make_parser().parse_args(argv)
    try:
        tasks = load_tasks(args.data)
        if args.command == "handoff":
            write_handoff(args.output, tasks)
            print(f"已生成阶段交接副本：{args.output}")
        elif args.command == "add":
            task = add_task(tasks, args.title)
            save_tasks(args.data, tasks)
            print(f"已添加 #{task['id']}: {task['title']}")
        elif args.command == "list":
            if not tasks:
                print("还没有学习任务。")
            for task in tasks:
                mark = "x" if task["done"] else " "
                print(f"[{mark}] #{task['id']} {task['title']}")
        elif args.command == "done":
            if not mark_done(tasks, args.id):
                print(f"没有找到任务 #{args.id}")
                return 1
            save_tasks(args.data, tasks)
            print(f"已完成任务 #{args.id}")
        elif args.command == "delete":
            if not delete_task(tasks, args.id):
                print(f"没有找到任务 #{args.id}")
                return 1
            save_tasks(args.data, tasks)
            print(f"已删除任务 #{args.id}")
        elif args.command == "search":
            matches = search_tasks(tasks, args.query)
            for task in matches:
                mark = "x" if task["done"] else " "
                print(f"[{mark}] #{task['id']} {task['title']}")
            if not matches:
                print("没有匹配的学习任务。")
        elif args.command == "summary":
            summary = summarize_tasks(tasks)
            print(f"共 {summary['total']} 项，完成 {summary['completed']} 项，待办 {summary['pending']} 项")
        return 0
    except ValueError as error:
        print(f"错误：{error}")
        return 2


if __name__ == "__main__":
    raise SystemExit(run())
