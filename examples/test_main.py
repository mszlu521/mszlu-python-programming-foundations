from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from main import add_task, delete_task, load_tasks, mark_done, normalize_title, run, save_tasks, search_tasks, summarize_tasks, validate_tasks


class TaskBehaviorTests(unittest.TestCase):
    def test_handoff_export_preserves_source_and_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "tasks.json"
            output = Path(directory) / "handoff" / "stage0-handoff.json"
            save_tasks(source, [
                {"id": 1, "title": "复习 HTTP 状态码", "done": True},
                {"id": 3, "title": "补一条回归测试", "done": False},
            ])
            original = source.read_bytes()

            self.assertEqual(run(["--data", str(source), "handoff", "--output", str(output)]), 0)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["schemaVersion"], 1)
            self.assertEqual(payload["producer"]["course"], "python-programming-foundations")
            self.assertEqual(payload["consumer"]["course"], "python-http-service-basics")
            self.assertEqual(payload["tasks"], load_tasks(source))
            self.assertEqual(source.read_bytes(), original)

            self.assertEqual(run(["--data", str(source), "handoff", "--output", str(output)]), 2)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), payload)

    def test_normalizes_title_and_rejects_invalid_values(self):
        self.assertEqual(normalize_title("  学习函数  "), "学习函数")
        for value in (" ", "x" * 121, "line\nbreak", "\ud800", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                normalize_title(value)

    def test_add_done_delete_and_ids(self):
        tasks = []
        first = add_task(tasks, "读教程")
        second = add_task(tasks, "写测试")
        self.assertEqual((first["id"], second["id"]), (1, 2))
        self.assertTrue(mark_done(tasks, 2))
        self.assertTrue(tasks[1]["done"])
        self.assertFalse(mark_done(tasks, 9))
        self.assertTrue(delete_task(tasks, 1))
        self.assertFalse(delete_task(tasks, 1))
        self.assertEqual(add_task(tasks, "继续学习")["id"], 3)

    def test_deleted_highest_id_can_be_reused(self):
        tasks = []
        add_task(tasks, "第一项")
        add_task(tasks, "第二项")
        self.assertTrue(delete_task(tasks, 2))
        replacement = add_task(tasks, "新任务")
        self.assertEqual(replacement["id"], 2)
        self.assertEqual([task["title"] for task in tasks], ["第一项", "新任务"])
        self.assertTrue(mark_done(tasks, 2))
        self.assertTrue(mark_done(tasks, 2))
        self.assertTrue(replacement["done"])

    def test_search_is_case_insensitive_and_summary_handles_empty_list(self):
        tasks = [
            {"id": 1, "title": "Python 文件操作", "done": True},
            {"id": 2, "title": "Go HTTP 服务", "done": False},
        ]
        self.assertEqual([task["id"] for task in search_tasks(tasks, "PYTHON")], [1])
        self.assertEqual(summarize_tasks(tasks), {"total": 2, "completed": 1, "pending": 1})
        self.assertEqual(summarize_tasks([]), {"total": 0, "completed": 0, "pending": 0})
        with self.assertRaises(ValueError):
            search_tasks(tasks, " ")

    def test_summary_counts_asymmetric_states(self):
        tasks = [
            {"id": 1, "title": "读教程", "done": True},
            {"id": 2, "title": "写测试", "done": True},
            {"id": 3, "title": "复盘错误", "done": False},
        ]
        self.assertEqual(summarize_tasks(tasks), {"total": 3, "completed": 2, "pending": 1})

    def test_missing_file_is_empty_and_round_trips_utf8(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "tasks.json"
            self.assertEqual(load_tasks(path), [])
            tasks = [add_task([], "学习 Python")]
            save_tasks(path, tasks)
            self.assertEqual(load_tasks(path), tasks)
            self.assertIn("学习 Python", path.read_text(encoding="utf-8"))

    def test_malformed_file_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            path.write_text("{bad", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "valid JSON"):
                load_tasks(path)
            self.assertEqual(path.read_text(encoding="utf-8"), "{bad")

    def test_missing_done_does_not_change_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            original = b'[{"id":1,"title":"read"}]'
            path.write_bytes(original)
            with self.assertRaisesRegex(ValueError, "invalid shape"):
                load_tasks(path)
            self.assertEqual(path.read_bytes(), original)

    def test_rejects_non_utf8_file_without_rewriting_it(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            path.write_bytes(b"\xff\xfe")
            with self.assertRaisesRegex(ValueError, "UTF-8"):
                load_tasks(path)
            self.assertEqual(path.read_bytes(), b"\xff\xfe")

    def test_rejects_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            path.write_text('[{"id":1,"id":2,"title":"a","done":false}]', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate JSON keys"):
                load_tasks(path)

    def test_rejects_wrong_shapes_duplicate_ids_and_wrong_boolean_types(self):
        invalid = (
            {"id": 1, "title": "a", "done": False},
            [{"id": 1, "title": "a", "done": 0}],
            [{"id": 1, "title": "a", "done": False}, {"id": 1, "title": "b", "done": True}],
            [{"id": True, "title": "a", "done": False}],
            [{"id": 1 << 63, "title": "a", "done": False}],
        )
        for payload in invalid:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                validate_tasks(payload)

    def test_task_limit_and_file_size_are_bounded(self):
        with self.assertRaisesRegex(ValueError, "full"):
            add_task([{"id": index + 1, "title": "a", "done": False} for index in range(500)], "b")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "large.json"
            path.write_text(" " * 256_001, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "256 KB"):
                load_tasks(path)

            # Field limits do not bound UTF-8 storage: each emoji needs four bytes.
            original = b'[{"id":1,"title":"keep","done":false}]'
            path.write_bytes(original)
            tasks = [{"id": index + 1, "title": "😀" * 120, "done": False}
                     for index in range(500)]
            self.assertEqual(len(validate_tasks(tasks)), 500)
            with self.assertRaisesRegex(ValueError, "256 KB"):
                save_tasks(path, tasks)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(sorted(p.name for p in path.parent.iterdir()), [path.name])

            # The rejected addition must not replace a file that was still readable.
            tasks = tasks[:475]
            save_tasks(path, tasks)
            self.assertEqual(load_tasks(path), tasks)
            original = path.read_bytes()
            with redirect_stdout(StringIO()):
                self.assertEqual(run(["--data", str(path), "add", "😀" * 120]), 2)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(load_tasks(path), tasks)

            # UTF-8 payload including its final newline fits exactly, on both OSes.
            boundary = [{"id": index + 100, "title": "😀" * 120, "done": False}
                        for index in range(475)]
            boundary[0]["title"] = "😀" * 113
            encoded = (json.dumps(boundary, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            self.assertEqual(len(encoded), 256_000)
            save_tasks(path, boundary)
            self.assertEqual(path.read_bytes(), encoded)
            self.assertEqual(load_tasks(path), boundary)
            boundary[0]["title"] += "a"
            with self.assertRaisesRegex(ValueError, "256 KB"):
                save_tasks(path, boundary)
            self.assertEqual(path.read_bytes(), encoded)

    def test_cli_add_list_done_and_delete_flow(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "tasks.json")
            output = StringIO()
            with redirect_stdout(output):
                self.assertEqual(run(["--data", path, "add", "复习 Python"]), 0)
                self.assertEqual(run(["--data", path, "list"]), 0)
                self.assertEqual(run(["--data", path, "done", "1"]), 0)
                self.assertEqual(run(["--data", path, "list"]), 0)
                self.assertEqual(run(["--data", path, "delete", "1"]), 0)
            self.assertIn("已添加 #1", output.getvalue())
            self.assertIn("[ ] #1 复习 Python", output.getvalue())
            self.assertIn("已完成任务 #1", output.getvalue())
            self.assertIn("[x] #1 复习 Python", output.getvalue())
            self.assertEqual(load_tasks(Path(path)), [])

    def test_cli_search_and_summary_do_not_modify_persisted_tasks(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            tasks = [
                {"id": 1, "title": "Python 文件操作", "done": True},
                {"id": 2, "title": "Go HTTP 服务", "done": False},
            ]
            save_tasks(path, tasks)
            original_bytes = path.read_bytes()
            output = StringIO()
            with redirect_stdout(output):
                self.assertEqual(run(["--data", str(path), "search", "python"]), 0)
                self.assertEqual(run(["--data", str(path), "summary"]), 0)
            self.assertIn("#1 Python 文件操作", output.getvalue())
            self.assertIn("共 2 项，完成 1 项，待办 1 项", output.getvalue())
            self.assertEqual(load_tasks(path), tasks)
            self.assertEqual(path.read_bytes(), original_bytes)

    def test_cli_rejects_malformed_file_without_overwriting_it(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            original_bytes = b'{"id": 1, broken'
            path.write_bytes(original_bytes)
            output = StringIO()
            with redirect_stdout(output):
                result = run(["--data", str(path), "list"])
            self.assertEqual(result, 2)
            self.assertIn("valid JSON", output.getvalue())
            self.assertEqual(path.read_bytes(), original_bytes)


if __name__ == "__main__":
    unittest.main()
