"""Tests for task_slicer.slicer using a mocked chat client."""

from __future__ import annotations

import unittest

from task_slicer.slicer import slice_task, _parse_steps


class FakeClient:
    def __init__(self, text: str) -> None:
        self.text = text
        self.calls = []

    def chat(self, messages):
        self.calls.append(messages)
        return self.text


class SliceTaskTests(unittest.TestCase):
    def test_parses_json_steps(self) -> None:
        client = FakeClient(
            '{"steps": [{"title": "Open the notebook", "details": "Just open it."}, '
            '{"title": "Write one sentence", "details": "Any sentence counts."}]}'
        )
        steps = slice_task("Write a chapter", client)
        self.assertEqual(len(steps), 2)
        self.assertEqual(steps[0]["title"], "Open the notebook")
        self.assertEqual(steps[0]["details"], "Just open it.")
        self.assertEqual(steps[1]["title"], "Write one sentence")
        self.assertTrue(client.calls)

    def test_handles_markdown_fence(self) -> None:
        client = FakeClient(
            "```json\n{\"steps\": [{\"title\": \"Step one\", \"details\": \"Do it\"}]}\n```"
        )
        steps = slice_task("Do a thing", client)
        self.assertEqual(len(steps), 1)
        self.assertEqual(steps[0]["title"], "Step one")

    def test_fallback_numbered_lines(self) -> None:
        client = FakeClient(
            "1. Open the file\n2. Write the header\n3. Save it"
        )
        steps = slice_task("Make a file", client)
        self.assertEqual(len(steps), 3)
        self.assertEqual(steps[0]["title"], "Open the file")
        self.assertEqual(steps[1]["title"], "Write the header")
        self.assertEqual(steps[2]["title"], "Save it")

    def test_fallback_bullets(self) -> None:
        client = FakeClient("- Buy milk\n- Wash one dish\n- Sit down")
        steps = slice_task("Evening reset", client)
        self.assertEqual(len(steps), 3)
        self.assertEqual(steps[1]["title"], "Wash one dish")

    def test_empty_reply_becomes_single_step(self) -> None:
        client = FakeClient("")
        steps = slice_task("Whatever", client)
        self.assertEqual(len(steps), 1)
        self.assertEqual(steps[0]["title"], "Review the task")


class ParseStepsTests(unittest.TestCase):
    def test_ignores_non_list_steps(self) -> None:
        self.assertEqual(_parse_steps('{"steps": "not a list"}'), [])

    def test_garbage_becomes_single_step(self) -> None:
        steps = _parse_steps("not json at all and no numbers")
        self.assertEqual(len(steps), 1)
        self.assertEqual(steps[0]["title"], "not json at all and no numbers")


if __name__ == "__main__":
    unittest.main()
