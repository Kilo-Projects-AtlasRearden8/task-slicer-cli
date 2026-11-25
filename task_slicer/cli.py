"""Command-line interface for task-slicer.

Commands:
    slice <task>          Break a big task into tiny ADHD-friendly steps.
    list                  List tracked tasks.
    show <id>             Show a task and its steps.
    done <id> <step>      Mark a step as done.
    export <format>       Export tracked tasks (json, md, csv).
    config                Show the resolved configuration.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .client import ChatClient, ClientError
from .config import Config, load_config
from .export import export_csv, export_json, export_markdown
from .slicer import slice_task
from .store import Store


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="task-slicer",
        description="Break big tasks into tiny, ADHD-friendly steps using a "
        "local OpenAI-compatible endpoint (default Ollama).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_slice = sub.add_parser("slice", help="slice a big task into tiny steps")
    p_slice.add_argument("task", help="the big task to break down")
    p_slice.add_argument("--no-save", action="store_true", help="do not save to local store")

    p_list = sub.add_parser("list", help="list tracked tasks")

    p_show = sub.add_parser("show", help="show a task and its steps")
    p_show.add_argument("id", help="task id")

    p_done = sub.add_parser("done", help="mark a step as done")
    p_done.add_argument("id", help="task id")
    p_done.add_argument("step", type=int, help="1-based step number")

    p_export = sub.add_parser("export", help="export tracked tasks")
    p_export.add_argument("format", choices=["json", "md", "csv"], help="export format")
    p_export.add_argument("out", help="output file path")

    sub.add_parser("config", help="show resolved configuration")

    return parser


def cmd_slice(args: argparse.Namespace, config: Config, store: Store) -> int:
    client = ChatClient(config)
    try:
        steps = slice_task(args.task, client)
    except ClientError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"Big task: {args.task}")
    print("Here are tiny steps you can start right now:")
    for idx, step in enumerate(steps, start=1):
        print(f"  {idx}. {step['title']}")
        if step.get("details"):
            print(f"      {step['details']}")

    if not args.no_save:
        task_id = store.add_task(args.task, steps)
        print(f"\nSaved as task {task_id}. Run `task-slicer show {task_id}` to view it.")
    return 0


def cmd_list(args: argparse.Namespace, store: Store) -> int:
    tasks = store.list_tasks()
    if not tasks:
        print("No tracked tasks yet. Run `task-slicer slice \"...\"` to create one.")
        return 0
    for task in tasks:
        steps = task.get("steps", [])
        done = sum(1 for s in steps if s.get("done"))
        print(f"{task['id']}  {task['task']}  ({done}/{len(steps)} steps done)")
    return 0


def cmd_show(args: argparse.Namespace, store: Store) -> int:
    task = store.get_task(args.id)
    if task is None:
        print(f"error: no task with id {args.id}", file=sys.stderr)
        return 1
    print(f"Task: {task['task']}")
    print(f"ID: {task['id']}")
    for idx, step in enumerate(task.get("steps", []), start=1):
        marker = "[x]" if step.get("done") else "[ ]"
        print(f"  {idx}. {marker} {step.get('title', '')}")
        if step.get("details"):
            print(f"      {step.get('details', '')}")
    return 0


def cmd_done(args: argparse.Namespace, store: Store) -> int:
    if store.mark_step_done(args.id, args.step - 1):
        print(f"Step {args.step} of task {args.id} marked done.")
        return 0
    print(f"error: could not mark step {args.step} of task {args.id} done", file=sys.stderr)
    return 1


def cmd_export(args: argparse.Namespace, store: Store) -> int:
    tasks = store.all_tasks()
    out = Path(args.out)
    if args.format == "json":
        export_json(tasks, out)
    elif args.format == "md":
        export_markdown(tasks, out)
    else:
        export_csv(tasks, out)
    print(f"Exported {len(tasks)} task(s) to {out} ({args.format})")
    return 0


def cmd_config(args: argparse.Namespace, config: Config, store: Store) -> int:
    print(f"endpoint: {config.endpoint}")
    print(f"model: {config.model}")
    print(f"api_key: {'set' if config.api_key else '(none)'}")
    print(f"data_dir: {config.data_dir}")
    print(f"timeout: {config.timeout}")
    return 0


_COMMAND_HANDLERS = {
    "slice": cmd_slice,
    "list": cmd_list,
    "show": cmd_show,
    "done": cmd_done,
    "export": cmd_export,
    "config": cmd_config,
}


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    config = load_config()
    store = Store(config.data_dir / "tasks.json")
    handler = _COMMAND_HANDLERS[args.command]
    return handler(args, config, store)


if __name__ == "__main__":
    raise SystemExit(main())
