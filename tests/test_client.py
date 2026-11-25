"""Tests for task_slicer.client with a mocked urllib (no network)."""

from __future__ import annotations

import json
import unittest
from unittest.mock import patch, MagicMock

from task_slicer.client import ChatClient, ClientError
from task_slicer.config import Config
from pathlib import Path


RESPONSE = {
    "choices": [{"message": {"content": "Hello from the mock endpoint."}}]
}


class FakeResponse:
    def __init__(self, data: bytes) -> None:
        self._data = data

    def read(self) -> bytes:
        return self._data

    def __enter__(self):
        return self

    def __exit__(self, *args) -> None:
        return None


class ClientTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = Config(
            endpoint="http://localhost:11434/v1",
            model="llama3.2",
            api_key=None,
            data_dir=Path("/tmp/task-slicer-tests"),
            timeout=5,
        )
        self.client = ChatClient(self.config)

    @patch("task_slicer.client.urllib.request.urlopen")
    def test_chat_returns_content(self, mock_urlopen) -> None:
        mock_urlopen.return_value = FakeResponse(json.dumps(RESPONSE).encode())
        result = self.client.chat([{"role": "user", "content": "hi"}])
        self.assertEqual(result, "Hello from the mock endpoint.")
        req = mock_urlopen.call_args[0][0]
        self.assertEqual(req.method, "POST")
        body = json.loads(req.data)
        self.assertEqual(body["model"], "llama3.2")
        self.assertFalse(body["stream"])

    @patch("task_slicer.client.urllib.request.urlopen")
    def test_sends_authorization_when_api_key_set(self, mock_urlopen) -> None:
        cfg = Config(
            endpoint="http://localhost:11434/v1",
            model="llama3.2",
            api_key="sk-test",
            data_dir=Path("/tmp/task-slicer-tests"),
            timeout=5,
        )
        client = ChatClient(cfg)
        mock_urlopen.return_value = FakeResponse(json.dumps(RESPONSE).encode())
        client.chat([{"role": "user", "content": "hi"}])
        req = mock_urlopen.call_args[0][0]
        headers = dict(req.header_items())
        self.assertEqual(headers.get("Authorization"), "Bearer sk-test")

    @patch("task_slicer.client.urllib.request.urlopen")
    def test_http_error_raises(self, mock_urlopen) -> None:
        import urllib.error

        mock_urlopen.side_effect = urllib.error.HTTPError(
            "http://localhost:11434/v1/chat/completions", 500, "boom", {}, None
        )
        with self.assertRaises(ClientError):
            self.client.chat([{"role": "user", "content": "hi"}])

    @patch("task_slicer.client.urllib.request.urlopen")
    def test_connection_error_raises(self, mock_urlopen) -> None:
        import urllib.error

        mock_urlopen.side_effect = urllib.error.URLError("refused")
        with self.assertRaises(ClientError):
            self.client.chat([{"role": "user", "content": "hi"}])


if __name__ == "__main__":
    unittest.main()
