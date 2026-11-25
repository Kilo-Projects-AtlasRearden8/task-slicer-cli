"""Tests for task_slicer.export using temporary files."""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

from task_slicer.export import export_csv, export_json, export_markdown


TASKS = [
    {
        "id": "abc12345",
        "task": "Write a chapter",
        "steps": [
            {"title": "Open notebook", "details": "Just open it.", "done": True},
            {"title": "Write one line", "details": "Anything counts.", "done": False},
        ],
    }
]


class ExportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = Path(__file__).resolve().parent / "_tmp_export"
        self.dir.mkdir(exist_ok=True)

    def tearDown(self) -> None:
        for p in self.dir.iterdir():
            p.unlink()
        self.dir.rmdir()

    def test_json(self) -> None:
        path = self.dir / "out.json"
        export_json(TASKS, path)
        data = json.loads(path.read_text())
        self.assertEqual(len(data["tasks"]), 1)
        self.assertEqual(data["tasks"][0]["id"], "abc12345")

    def test_markdown(self) -> None:
        path = self.dir / "out.md"
        export_markdown(TASKS, path)
        text = path.read_text()
        self.assertIn("Write a chapter", text)
        self.assertIn("[x] Open notebook", text)
        self.assertIn("[ ] Write one line", text)

    def test_csv(self) -> None:
        path = self.dir / "out.csv"
        export_csv(TASKS, path)
        with path.open() as fh:
            rows = list(csv.reader(fh))
        self.assertEqual(rows[0], ["task_id", "task", "step_index", "step_title", "details", "done"])
        self.assertEqual(rows[1], ["abc12345", "Write a chapter", "1", "Open notebook", "Just open it.", "1"])
        self.assertEqual(rows[2], ["abc12345", "Write a chapter", "2", "Write one line", "Anything counts.", "0"])


if __name__ == "__main__":
    unittest.main()
