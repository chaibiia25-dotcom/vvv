from pathlib import Path

import pytest

from vvv.core import Task, TaskBoard


def test_task_roundtrip() -> None:
    task = Task(title="Write docs")
    loaded = Task.from_dict(task.to_dict())

    assert loaded.task_id == task.task_id
    assert loaded.title == "Write docs"
    assert loaded.done is False


def test_task_from_dict_missing_fields() -> None:
    with pytest.raises(ValueError, match="Missing required task fields"):
        Task.from_dict({"title": "x"})


def test_board_add_and_reload(tmp_path: Path) -> None:
    db = tmp_path / "tasks.json"
    board = TaskBoard(db)

    created = board.add_task("Task A")
    assert created.title == "Task A"

    second = TaskBoard(db)
    second.load()
    tasks = second.list_tasks()

    assert len(tasks) == 1
    assert tasks[0].title == "Task A"


def test_complete_and_remove(tmp_path: Path) -> None:
    db = tmp_path / "tasks.json"
    board = TaskBoard(db)
    task = board.add_task("Task to close")

    completed = board.complete_task(task.task_id)
    assert completed.done is True

    removed = board.remove_task(task.task_id)
    assert removed.task_id == task.task_id
    assert board.list_tasks() == []


def test_add_empty_title_raises(tmp_path: Path) -> None:
    board = TaskBoard(tmp_path / "tasks.json")

    with pytest.raises(ValueError, match="cannot be empty"):
        board.add_task("   ")
