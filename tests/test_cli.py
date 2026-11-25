"""Tests for task_slicer.cli using mocked client and store (no network)."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from task_slicer.cli import main
from task_slicer.config import Config


class FakeClient:
    def __init__(self, text: str) -> None:
        self.text = text
        self.calls = []

    def chat(self, messages):
        self.calls.append(messages)
        return self.text


class FakeStore:
    def __init__(self) -> None:
        self.tasks = []
        self.done = []

    def add_task(self, task, steps):
        task_id = "abc12345"
        self.tasks.append((task, steps))
        return task_id

    def list_tasks(self):
        return self.tasks

    def get_task(self, task_id):
        return None

    def mark_step_done(self, task_id, step_index):
        self.done.append((task_id, step_index))
        return True

    def all_tasks(self):
        return self.tasks


class CliTests(unittest.TestCase):
    def run_cli(self, argv, client, store, config):
        import task_slicer.cli as cli_mod

        orig_client = cli_mod.ChatClient
        orig_store = cli_mod.Store
        orig_config = cli_mod.load_config
        cli_mod.ChatClient = lambda cfg: client
        cli_mod.Store = lambda path: store
        cli_mod.load_config = lambda: config
        try:
            out = io.StringIO()
            with redirect_stdout(out):
                rc = main(argv)
            return rc, out.getvalue()
        finally:
            cli_mod.ChatClient = orig_client
            cli_mod.Store = orig_store
            cli_mod.load_config = orig_config

    def test_slice_prints_steps_and_saves(self) -> None:
        client = FakeClient(
            '{"steps": [{"title": "Open the notebook", "details": "Just open it."}]}'
        )
        store = FakeStore()
        config = Config(
            endpoint="http://localhost:11434/v1",
            model="llama3.2",
            api_key=None,
            data_dir=Path("/tmp/task-slicer-tests"),
            timeout=5,
        )
        rc, output = self.run_cli(["slice", "Write a chapter"], client, store, config)
        self.assertEqual(rc, 0)
        self.assertIn("Open the notebook", output)
        self.assertIn("Just open it.", output)
        self.assertEqual(len(store.tasks), 1)

    def test_slice_no_save(self) -> None:
        client = FakeClient('{"steps": [{"title": "Step one", "details": ""}]}')
        store = FakeStore()
        config = Config(
            endpoint="http://localhost:11434/v1",
            model="llama3.2",
            api_key=None,
            data_dir=Path("/tmp/task-slicer-tests"),
            timeout=5,
        )
        rc, output = self.run_cli(
            ["slice", "Do a thing", "--no-save"], client, store, config
        )
        self.assertEqual(rc, 0)
        self.assertEqual(len(store.tasks), 0)

    def test_config_prints_endpoint(self) -> None:
        client = FakeClient("")
        store = FakeStore()
        config = Config(
            endpoint="http://localhost:11434/v1",
            model="llama3.2",
            api_key=None,
            data_dir=Path("/tmp/task-slicer-tests"),
            timeout=5,
        )
        rc, output = self.run_cli(["config"], client, store, config)
        self.assertEqual(rc, 0)
        self.assertIn("http://localhost:11434/v1", output)


if __name__ == "__main__":
    unittest.main()
