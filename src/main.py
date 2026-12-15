import typer
from typing import Annotated

from task import Status
from task_manager import TaskManager
from util import parse_status, mark_task


task_manager = TaskManager()
app = typer.Typer(
    name = "podo",
    help = "Command your tasks from your command line.",
    rich_markup_mode = None
)

@app.command("new-task", hidden=True)
@app.command("new")
def new_task(
    name: Annotated[str, typer.Argument(help="Task name (30 characters or below).")],
    status: Annotated[str, typer.Argument(
        help="Task status. Available options: <NOT_STARTED|IN_PROGRESS|DONE|0|1|2>"
    )] = "NOT_STARTED",
    desc: Annotated[str, typer.Argument(
        help="Task description (60 characters or below). [optional]",
        show_default=False,
    )] = "<N/A>"
) -> None:
    """Create a new task with name, status, and description."""

    try:
        new_task = task_manager.add_task(name, desc, parse_status(status))
        typer.echo(f"\n[ADDED A NEW TASK]\n\n{new_task}")
    except ValueError as err:
        typer.echo(err)


@app.command("get-task", hidden=True)
@app.command("get")
def get_task(
    id: Annotated[str, typer.Argument(help="Task ID.")]
) -> None:
    """Retrieve a task given its ID."""

    try:
        retrieved_task = task_manager.get_task(id)
        typer.echo(f"\n[RETRIEVED A TASK]\n\n{retrieved_task}")
    except ValueError as err:
        typer.echo(err)


@app.command("update-task", hidden=True)
@app.command("update")
def update_task(
    id: Annotated[str, typer.Argument(help="Task ID.")],
    new_name: Annotated[str, typer.Option("-n", "--name", show_default=False,
        help="Task name (30 characters or below)."
    )] = "",
    new_status: Annotated[str, typer.Option("-s", "--status", show_default=False,
        help="Task status. Available options: <NOT_STARTED|IN_PROGRESS|DONE|0|1|2>"
    )] = "",
    new_desc: Annotated[str, typer.Option("-d", "--desc", show_default=False,
        help="Task description (60 characters or below)."
    )] = "",
) -> None:
    """Update a task given its ID."""

    if not (new_name or new_status or new_desc):
        typer.echo("\n[FAILED] There is nothing to update.")
        return

    try:
        updated_task = task_manager.update_task(id, new_name, new_status, new_desc)
        typer.echo(f"\n[UPDATED A TASK]\n\n{updated_task}")
    except ValueError as err:
        typer.echo(err)


@app.command("delete-task")
@app.command("del", hidden=True)
def delete(
    id: Annotated[str, typer.Argument(help="Task ID.")] = "",
    force: Annotated[bool, typer.Option(
        "--force", show_default=False, help="Force deletion (no confirmation)."
    )] = False,
    all: Annotated[bool, typer.Option(
        "--all", "-a", show_default=False, help="Delete all tasks."
    )] = False
) -> None:
    """Delete a task given its ID (or delete all if specified)."""

    if not force and not all and not typer.confirm(default = False,
        text="Are you sure you want to delete this task?"
    ):
        typer.echo("\n[FAILED] Nothing was deleted.")
        return

    if all:
        if not typer.confirm(default = False,
            text="You're deleting everything! This action is DESTRUCTIVE. Proceed?"
        ):
            typer.echo("\n[FAILED] Nothing was deleted.")
            return

        count = task_manager.delete_all()
        typer.echo(f"\n[DELETED ALL TASK] {count} tasks were deleted.")
        return

    try:
        deleted_task = task_manager.delete_task(id)
        typer.echo(f"\n[DELETED A TASK]\n\n{deleted_task}")
    except ValueError as err:
        typer.echo(err)


@app.command("list")
@app.command("ls", hidden=True)
def list(
    done: Annotated[bool, typer.Option(
        "--done", help="Show only tasks that are DONE"
    )] = False,
    in_progress: Annotated[bool, typer.Option(
        "--in-progress", help="Show only tasks that are IN_PROGRESS"
    )] = False,
    not_started: Annotated[bool, typer.Option(
        "--not-started", help="Show only tasks that are NOT_STARTED"
    )] = False
) -> None:
    """List all tasks or tasks of certain type if specified."""

    typer.echo()
    typer.echo(task_manager.list_tasks(done, in_progress, not_started))


@app.command("stats")
def stats() -> None:
    """Get the overall progress of your todo list."""

    comments = [
        "Great progress!!! Keep it up buddy!",
        "Don't be a jack of all trades dude. Try to do only a few at a time.",
        "LOCK IN lil bro!!! Even the Big Mac don't want you."
    ]

    counts = [ task_manager.done, task_manager.in_progress, task_manager.not_started ]
    trend = counts.index(max(counts))

    typer.echo("\nProgress:")

    check = 0
    attr = [ "DONE", "IN PROGRESS", "NOT STARTED" ]
    for i in range(3):
        typer.echo(f"- {attr[i]:<11}\t{counts[i]}")
        check += counts[i]

    if not check:
        typer.echo("\nHmm...no task to inspect yet. Why don't you start something?\n")
        return

    typer.echo(f"\n{comments[trend]}\n")


@app.command("mark-done")
def mark_done(id: Annotated[str, typer.Argument(help="Task ID")]) -> None:
    """Mark task as DONE"""

    mark_task(task_manager, id, Status.DONE)

@app.command("mark-in-progress")
def mark_in_progress(id: Annotated[str, typer.Argument(help="Task ID")]) -> None:
    """Mark task as IN PROGRESS"""

    mark_task(task_manager, id, Status.IN_PROGRESS)

@app.command("mark-not-started")
def mark_not_started(id: Annotated[str, typer.Argument(help="Task ID")]) -> None:
    """Mark task as NOT STARTED"""

    mark_task(task_manager, id, Status.NOT_STARTED)


if __name__ == "__main__":
    app()
