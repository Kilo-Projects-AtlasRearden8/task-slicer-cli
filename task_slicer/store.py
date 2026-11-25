"""Local JSON tracking of sliced tasks and their steps.

All data lives on disk in a single JSON file under the configured data
directory. Nothing is ever sent anywhere except the LLM endpoint.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any


class Store:
    """Append-on-update JSON store for tasks and steps."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._data: dict[str, Any] = self._load()

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"tasks": []}
        try:
            with self.path.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
        except (json.JSONDecodeError, OSError):
            return {"tasks": []}
        if not isinstance(data, dict) or not isinstance(data.get("tasks"), list):
            return {"tasks": []}
        return data

    def save(self) -> None:
        with self.path.open("w", encoding="utf-8") as fh:
            json.dump(self._data, fh, indent=2)

    def add_task(self, task: str, steps: list[dict[str, str]]) -> str:
        task_id = uuid.uuid4().hex[:8]
        entry: dict[str, Any] = {
            "id": task_id,
            "task": task,
            "steps": [
                {"title": s.get("title", ""), "details": s.get("details", ""), "done": False}
                for s in steps
            ],
        }
        self._data["tasks"].append(entry)
        self.save()
        return task_id

    def list_tasks(self) -> list[dict[str, Any]]:
        return list(self._data["tasks"])

    def get_task(self, task_id: str) -> dict[str, Any] | None:
        for task in self._data["tasks"]:
            if task["id"] == task_id:
                return task
        return None

    def mark_step_done(self, task_id: str, step_index: int) -> bool:
        task = self.get_task(task_id)
        if task is None:
            return False
        steps = task["steps"]
        if step_index < 0 or step_index >= len(steps):
            return False
        steps[step_index]["done"] = True
        self.save()
        return True

    def all_tasks(self) -> list[dict[str, Any]]:
        return self.list_tasks()
