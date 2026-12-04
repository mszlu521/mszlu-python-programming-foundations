import json
from pathlib import Path
import unittest

from main import validate_tasks


class Stage0HandoffTests(unittest.TestCase):
    def test_contract_and_tasks_are_valid_for_the_next_course(self) -> None:
        payload = json.loads(Path("stage0-handoff.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["schemaVersion"], 1)
        self.assertEqual(payload["producer"]["course"], "python-programming-foundations")
        self.assertEqual(payload["consumer"], {
            "course": "python-http-service-basics",
            "fixture": "fixtures/stage0-handoff.v1.json",
        })
        self.assertEqual(payload["taskContract"]["titleMaxUnicodeCodePoints"], 120)
        self.assertEqual(validate_tasks(payload["tasks"]), payload["tasks"])


if __name__ == "__main__":
    unittest.main()
