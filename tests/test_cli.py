from pathlib import Path

import pytest

from vvv.cli import _format_task_line, _render_header, main


def test_cli_add_list_done_remove_fr(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    db = tmp_path / "tasks.json"

    assert main(["--db", str(db), "--lang", "fr", "add", "Ship release"]) == 0
    add_out = capsys.readouterr().out.strip()
    task_id = add_out.split(": ", maxsplit=1)[1]

    assert main(["--db", str(db), "--lang", "fr", "list"]) == 0
    list_out = capsys.readouterr().out
    assert "=== Vos tâches ===" in list_out
    assert "Ship release" in list_out
    assert task_id in list_out

    assert main(["--db", str(db), "--lang", "fr", "done", task_id]) == 0
    done_out = capsys.readouterr().out
    assert "Tâche terminée" in done_out

    assert main(["--db", str(db), "--lang", "fr", "remove", task_id]) == 0
    remove_out = capsys.readouterr().out
    assert "Tâche supprimée" in remove_out


def test_cli_arabic_language(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    db = tmp_path / "tasks.json"

    assert main(["--db", str(db), "--lang", "ar", "add", "مهمة تجريبية"]) == 0
    add_out = capsys.readouterr().out
    assert "تم إنشاء المهمة" in add_out

    assert main(["--db", str(db), "--lang", "ar", "list"]) == 0
    list_out = capsys.readouterr().out
    assert "=== مهامك ===" in list_out
    assert "مهمة تجريبية" in list_out
    assert "أُنشئت:" in list_out


def test_cli_done_unknown_id(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    db = tmp_path / "tasks.json"

    exit_code = main(["--db", str(db), "done", "unknown"])
    assert exit_code == 1
    err = capsys.readouterr().err
    assert "Task not found" in err
    assert "'" not in err


def test_cli_helper_rendering() -> None:
    header_fr = _render_header("fr")
    header_ar = _render_header("ar")
    line_fr = _format_task_line("abc", "Task title", False, "2026-01-01T00:00:00+00:00", "fr")
    line_ar = _format_task_line("xyz", "عنوان", True, "2026-01-01T00:00:00+00:00", "ar")

    assert "Vos tâches" in header_fr
    assert "مهامك" in header_ar
    assert line_fr.startswith("○ abc")
    assert "créée:" in line_fr
    assert line_ar.startswith("✓ xyz")
    assert "أُنشئت:" in line_ar
