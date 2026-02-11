"""Command-line interface for VVV task manager."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Final

from .core import TaskBoard

DEFAULT_DB = Path.home() / ".vvv" / "tasks.json"

MESSAGES: Final[dict[str, dict[str, str]]] = {
    "fr": {
        "description": "Gestionnaire de tâches local (add/list/done/remove)",
        "examples": (
            "Exemples:\n"
            "  vvv --lang fr add \"Préparer la release\"\n"
            "  vvv --lang fr list\n"
            "  vvv --lang fr done <task_id>\n"
            "  vvv --lang fr remove <task_id>"
        ),
        "db_help": "Chemin de stockage JSON (défaut: {path})",
        "lang_help": "Langue d'interface (fr ou ar)",
        "add_help": "Ajouter une tâche",
        "add_title_help": "Titre de la tâche",
        "list_help": "Lister les tâches",
        "done_help": "Marquer une tâche terminée",
        "remove_help": "Supprimer une tâche",
        "task_id_help": "Identifiant de la tâche",
        "created": "créée",
        "header": "=== Vos tâches ===",
        "no_tasks": "Aucune tâche pour le moment.",
        "task_created": "✅ Tâche créée: {task_id}",
        "task_done": "✅ Tâche terminée: {task_id}",
        "task_removed": "🗑️ Tâche supprimée: {task_id}",
        "error": "Erreur: {message}",
    },
    "ar": {
        "description": "مدير مهام محلي (add/list/done/remove)",
        "examples": (
            "أمثلة:\n"
            "  vvv --lang ar add \"تحضير الإصدار\"\n"
            "  vvv --lang ar list\n"
            "  vvv --lang ar done <task_id>\n"
            "  vvv --lang ar remove <task_id>"
        ),
        "db_help": "مسار ملف JSON للتخزين (الافتراضي: {path})",
        "lang_help": "لغة الواجهة (fr أو ar)",
        "add_help": "إضافة مهمة",
        "add_title_help": "عنوان المهمة",
        "list_help": "عرض المهام",
        "done_help": "تحديد المهمة كمكتملة",
        "remove_help": "حذف المهمة",
        "task_id_help": "معرّف المهمة",
        "created": "أُنشئت",
        "header": "=== مهامك ===",
        "no_tasks": "لا توجد مهام حالياً.",
        "task_created": "✅ تم إنشاء المهمة: {task_id}",
        "task_done": "✅ تم إكمال المهمة: {task_id}",
        "task_removed": "🗑️ تم حذف المهمة: {task_id}",
        "error": "خطأ: {message}",
    },
}


def build_parser() -> argparse.ArgumentParser:
    """Build CLI parser and subcommands."""
    parser = argparse.ArgumentParser(
        prog="vvv",
        description=MESSAGES["fr"]["description"],
        epilog=MESSAGES["fr"]["examples"],
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB,
        help=MESSAGES["fr"]["db_help"].format(path=DEFAULT_DB),
    )
    parser.add_argument(
        "--lang",
        choices=("fr", "ar"),
        default="fr",
        help=MESSAGES["fr"]["lang_help"],
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help=MESSAGES["fr"]["add_help"])
    add_parser.add_argument("title", help=MESSAGES["fr"]["add_title_help"])

    subparsers.add_parser("list", help=MESSAGES["fr"]["list_help"])

    done_parser = subparsers.add_parser("done", help=MESSAGES["fr"]["done_help"])
    done_parser.add_argument("task_id", help=MESSAGES["fr"]["task_id_help"])

    remove_parser = subparsers.add_parser("remove", help=MESSAGES["fr"]["remove_help"])
    remove_parser.add_argument("task_id", help=MESSAGES["fr"]["task_id_help"])

    return parser


def _msg(lang: str, key: str) -> str:
    return MESSAGES.get(lang, MESSAGES["fr"])[key]


def _format_task_line(task_id: str, title: str, done: bool, created_at: str, lang: str) -> str:
    """Format one task for terminal output."""
    state = "✓" if done else "○"
    return f"{state} {task_id} | {title} ({_msg(lang, 'created')}: {created_at})"


def _render_header(lang: str) -> str:
    """Render list command header."""
    return f"\n{_msg(lang, 'header')}"


def main(argv: list[str] | None = None) -> int:
    """Run CLI and return process-like exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    lang = args.lang

    board = TaskBoard(args.db)
    board.load()

    try:
        if args.command == "add":
            task = board.add_task(args.title)
            print(_msg(lang, "task_created").format(task_id=task.task_id))
            return 0

        if args.command == "list":
            tasks = board.list_tasks()
            if not tasks:
                print(_msg(lang, "no_tasks"))
                return 0

            print(_render_header(lang))
            for task in tasks:
                print(_format_task_line(task.task_id, task.title, task.done, task.created_at, lang))
            return 0

        if args.command == "done":
            task = board.complete_task(args.task_id)
            print(_msg(lang, "task_done").format(task_id=task.task_id))
            return 0

        if args.command == "remove":
            task = board.remove_task(args.task_id)
            print(_msg(lang, "task_removed").format(task_id=task.task_id))
            return 0
    except ValueError as error:
        print(_msg(lang, "error").format(message=error), file=sys.stderr)
        return 2
    except KeyError as error:
        message = error.args[0] if error.args else "Task not found"
        print(_msg(lang, "error").format(message=message), file=sys.stderr)
        return 1

    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
