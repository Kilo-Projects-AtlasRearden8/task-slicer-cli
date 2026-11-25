"""HTTP client for OpenAI-compatible chat endpoints (default Ollama).

Uses only the standard library so the tool runs with no external
dependencies. A bearer token is sent only when an API key is configured.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from .config import Config


class ClientError(Exception):
    """Raised when the LLM endpoint returns an error or is unreachable."""


class ChatClient:
    """Thin wrapper around an OpenAI-compatible /chat/completions endpoint."""

    def __init__(self, config: Config) -> None:
        self.config = config

    def chat(self, messages: list[dict[str, str]]) -> str:
        """Send a chat completion request and return the assistant's text."""
        payload: dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "temperature": 0.3,
            "stream": False,
        }
        body = json.dumps(payload).encode("utf-8")

        headers: dict[str, str] = {
            "Content-Type": "application/json",
        }
        if self.config.api_key:
            headers["Authorization"] = f"Bearer {self.config.api_key}"

        request = urllib.request.Request(
            self.config.chat_url,
            data=body,
            headers=headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                request, timeout=self.config.timeout
            ) as response:
                raw = response.read()
        except urllib.error.URLError as exc:
            raise ClientError(f"could not reach endpoint {self.config.chat_url}: {exc}") from exc
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise ClientError(
                f"endpoint {self.config.chat_url} returned HTTP {exc.code}: {detail}"
            ) from exc

        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ClientError(f"endpoint returned invalid JSON: {exc}") from exc

        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ClientError(f"unexpected response shape: {data!r}") from exc
