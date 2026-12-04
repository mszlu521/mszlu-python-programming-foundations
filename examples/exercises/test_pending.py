"""Extension acceptance tests; run explicitly after reading WORKBOOK.md."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from main import pending_tasks, run, save_tasks


class PendingTests(unittest.TestCase):
    def invoke(self, path, *commands):
        output = StringIO()
        with redirect_stdout(output):
            code = run(["--data", str(path), *commands])
        return code, output.getvalue()

    def test_empty_and_all_done(self):
        self.assertEqual(pending_tasks([]), [])
        self.assertEqual(pending_tasks([{"id": 1, "title": "A", "done": True}]), [])

    def test_order_and_detached_records(self):
        tasks = [
            {"id": 1, "title": "已读", "done": True},
            {"id": 2, "title": "写测试", "done": False},
            {"id": 3, "title": "已完成", "done": True},
            {"id": 4, "title": "复盘", "done": False},
        ]
        before = deepcopy(tasks)
        result = pending_tasks(tasks)
        self.assertEqual([task["id"] for task in result], [2, 4])
        result[0]["title"] = "只修改返回值"
        result.clear()
        self.assertEqual(tasks, before)

    def test_cli_preserves_bytes_and_full_list(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            save_tasks(path, [
                {"id": 1, "title": "读课程", "done": True},
                {"id": 2, "title": "复核接口", "done": False},
            ])
            before = path.read_bytes()
            self.assertEqual(self.invoke(path, "pending"), (0, "[ ] #2 复核接口\n"))
            self.assertEqual(path.read_bytes(), before)
            code, output = self.invoke(path, "list")
            self.assertEqual(code, 0)
            self.assertIn("[x] #1 读课程", output)
            self.assertIn("[ ] #2 复核接口", output)

    def test_missing_file_query_does_not_create_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.json"
            self.assertEqual(self.invoke(path, "pending"), (0, "还没有待办任务。\n"))
            self.assertFalse(path.exists())

    def test_extra_argument_is_argparse_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.json"
            errors = StringIO()
            with redirect_stderr(errors), self.assertRaises(SystemExit) as failure:
                run(["--data", str(path), "pending", "extra"])
            self.assertEqual(failure.exception.code, 2)
            self.assertIn("unrecognized arguments", errors.getvalue())
            self.assertFalse(path.exists())

    def test_corrupt_file_is_not_rewritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            path.write_bytes(b"{broken")
            code, output = self.invoke(path, "pending")
            self.assertEqual(code, 2)
            self.assertIn("valid JSON", output)
            self.assertEqual(path.read_bytes(), b"{broken")


if __name__ == "__main__":
    unittest.main()
