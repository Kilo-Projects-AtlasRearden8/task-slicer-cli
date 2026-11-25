"""Core task-slicing logic.

Asks the LLM to break a big task into tiny, ADHD-friendly steps and parses
the reply into a list of step dicts. A best-effort fallback parser handles
non-JSON replies gracefully.
"""

from __future__ import annotations

import json
import re
from typing import Any

from .client import ChatClient

SYSTEM_PROMPT = (
    "You are a kind, patient productivity coach. Break the user's big task "
    "into tiny, ADHD-friendly steps. Each step must be concrete, actionable, "
    "and small enough to start in under ten minutes. Order the steps. Respond "
    "with JSON only: an object with a single key \"steps\" whose value is a "
    "list of objects, each with keys \"title\" (short) and \"details\" "
    "(one or two sentences). No markdown fences, no extra text."
)

STEP_TITLE_RE = re.compile(r"^\s*\d+\.\s*(.+?)\s*$", re.MULTILINE)


def _strip_fences(text: str) -> str:
    """Remove optional markdown code fences surrounding the reply."""
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        stripped = "\n".join(lines).strip()
    return stripped


def slice_task(task: str, client: ChatClient) -> list[dict[str, str]]:
    """Break ``task`` into tiny steps using ``client``."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": task},
    ]
    text = client.chat(messages)
    return _parse_steps(text)


def _parse_steps(text: str) -> list[dict[str, str]]:
    """Parse the LLM reply into step dicts, with a non-JSON fallback."""
    cleaned = _strip_fences(text)
    data: Any = None
    parsed_json = False
    try:
        data = json.loads(cleaned)
        parsed_json = True
    except json.JSONDecodeError:
        data = None

    if isinstance(data, dict) and isinstance(data.get("steps"), list):
        steps = []
        for item in data["steps"]:
            if isinstance(item, dict):
                steps.append(
                    {
                        "title": str(item.get("title", "")).strip(),
                        "details": str(item.get("details", "")).strip(),
                    }
                )
        if steps:
            return steps

    # Fallback: treat numbered or bulleted lines as step titles.
    steps = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        matched = STEP_TITLE_RE.match(line)
        if matched:
            steps.append({"title": matched.group(1).strip(), "details": ""})
            continue
        if line[0] in "-•*":
            steps.append({"title": line[1:].strip(), "details": ""})
    if steps:
        return steps

    # Valid JSON but unusable shape: return empty rather than garbage.
    if parsed_json:
        return []

    # Last resort: whole reply as a single step.
    return [{"title": text.strip() or "Review the task", "details": ""}]
