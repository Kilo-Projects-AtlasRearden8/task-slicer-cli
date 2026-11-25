"""Configuration for task-slicer.

Reads settings from environment variables with sensible local-first defaults.
No secrets are required; the OpenAI-compatible endpoint (default Ollama) is
reached over plain HTTP and an API key is optional.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


DEFAULT_ENDPOINT = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3.2"
DEFAULT_DATA_DIR = str(Path.home() / ".task-slicer")
REQUEST_TIMEOUT = 60


@dataclass
class Config:
    endpoint: str
    model: str
    api_key: str | None
    data_dir: Path
    timeout: int

    @property
    def chat_url(self) -> str:
        return self.endpoint.rstrip("/") + "/chat/completions"


def load_config() -> Config:
    """Load configuration from environment variables."""
    return Config(
        endpoint=os.environ.get("TASK_SLICER_ENDPOINT", DEFAULT_ENDPOINT),
        model=os.environ.get("TASK_SLICER_MODEL", DEFAULT_MODEL),
        api_key=os.environ.get("TASK_SLICER_API_KEY"),
        data_dir=Path(os.environ.get("TASK_SLICER_DATA_DIR", DEFAULT_DATA_DIR)),
        timeout=int(os.environ.get("TASK_SLICER_TIMEOUT", str(REQUEST_TIMEOUT))),
    )
