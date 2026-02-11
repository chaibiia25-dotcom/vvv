"""Core business logic for task management."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4


def _now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(slots=True)
class Task:
    """Represents one actionable task."""

    title: str
    done: bool = False
    task_id: str = field(default_factory=lambda: uuid4().hex)
    created_at: str = field(default_factory=_now_utc_iso)

    def to_dict(self) -> dict[str, Any]:
        """Serialize the task to a JSON-compatible dictionary."""
        return {
            "task_id": self.task_id,
            "title": self.title,
            "done": self.done,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Task:
        """Deserialize a task from a dictionary."""
        required = {"task_id", "title", "done", "created_at"}
        missing = required.difference(data.keys())
        if missing:
            missing_sorted = ", ".join(sorted(missing))
            raise ValueError(f"Missing required task fields: {missing_sorted}")

        return cls(
            task_id=str(data["task_id"]),
            title=str(data["title"]),
            done=bool(data["done"]),
            created_at=str(data["created_at"]),
        )


class TaskBoard:
    """Manages a collection of tasks with JSON persistence."""

    def __init__(self, storage_path: Path) -> None:
        self.storage_path = storage_path
        self.tasks: list[Task] = []

    def load(self) -> None:
        """Load tasks from disk if file exists."""
        if not self.storage_path.exists():
            self.tasks = []
            return

        raw = self.storage_path.read_text(encoding="utf-8")
        payload = json.loads(raw)

        if not isinstance(payload, list):
            raise ValueError("Invalid data format: expected a list of tasks")

        self.tasks = [Task.from_dict(entry) for entry in payload]

    def save(self) -> None:
        """Persist tasks to disk."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        data = [task.to_dict() for task in self.tasks]
        self.storage_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add_task(self, title: str) -> Task:
        """Add a new task and persist state."""
        cleaned = title.strip()
        if not cleaned:
            raise ValueError("Task title cannot be empty")

        task = Task(title=cleaned)
        self.tasks.append(task)
        self.save()
        return task

    def list_tasks(self) -> list[Task]:
        """Return all tasks in creation order."""
        return list(self.tasks)

    def complete_task(self, task_id: str) -> Task:
        """Mark a task as done and persist state."""
        for task in self.tasks:
            if task.task_id == task_id:
                task.done = True
                self.save()
                return task
        raise KeyError(f"Task not found: {task_id}")

    def remove_task(self, task_id: str) -> Task:
        """Delete a task and persist state."""
        for index, task in enumerate(self.tasks):
            if task.task_id == task_id:
                removed = self.tasks.pop(index)
                self.save()
                return removed
        raise KeyError(f"Task not found: {task_id}")
