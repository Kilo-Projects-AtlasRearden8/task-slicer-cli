"""Tests for task_slicer.store using a temporary JSON file."""

from __future__ import annotations

import unittest
from pathlib import Path

from task_slicer.store import Store


class StoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(__file__).resolve().parent / "_tmp_store.json"
        if self.tmp.exists():
            self.tmp.unlink()
        self.store = Store(self.tmp)

    def tearDown(self) -> None:
        if self.tmp.exists():
            self.tmp.unlink()

    def test_add_and_list(self) -> None:
        task_id = self.store.add_task("Write a chapter", [
            {"title": "Open notebook", "details": "Just open it."},
            {"title": "Write one line", "details": "Anything counts."},
        ])
        self.assertEqual(len(task_id), 8)
        tasks = self.store.list_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["id"], task_id)
        self.assertEqual(tasks[0]["task"], "Write a chapter")
        self.assertEqual(len(tasks[0]["steps"]), 2)
        self.assertFalse(tasks[0]["steps"][0]["done"])

    def test_get_and_mark_done(self) -> None:
        task_id = self.store.add_task("Task A", [{"title": "Step one", "details": ""}])
        task = self.store.get_task(task_id)
        self.assertIsNotNone(task)
        self.assertTrue(self.store.mark_step_done(task_id, 0))
        self.assertTrue(self.store.get_task(task_id)["steps"][0]["done"])
        self.assertFalse(self.store.mark_step_done("nope", 0))
        self.assertFalse(self.store.mark_step_done(task_id, 99))

    def test_persists_across_instances(self) -> None:
        self.store.add_task("Persistent task", [{"title": "S", "details": ""}])
        store2 = Store(self.tmp)
        self.assertEqual(len(store2.list_tasks()), 1)

    def test_get_task_missing(self) -> None:
        self.assertIsNone(self.store.get_task("missing"))


if __name__ == "__main__":
    unittest.main()
