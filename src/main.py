import typer
from typing import Annotated

from util import HELP

from task import Status
from task_manager import TaskManager


app = typer.Typer(
    name = "podo",
    rich_markup_mode = None
)

task_manager = TaskManager()


def parse_status(value: str) -> Status:
    value = value.strip().upper()

    try:
        return Status[value]
    except KeyError:
        try:
            return Status(int(value))
        except (ValueError, TypeError) as error:
            raise typer.BadParameter(
              "Invalid status. Only use NOT_STARTED, IN_PROGRESS, 0, or 1."
            ) from error


@app.command("add")
def add(
    name: Annotated[
        str, typer.Argument(
            help = "Task name (1 to 30 characters)"
        )
    ],
    desc: Annotated[
        str, typer.Argument(
            help = "Task description (no longer than 60 characters)",
            show_default = False,
        )
    ] = "",
    status: Annotated[
        str, typer.Argument(
            help = "Task status name or value: <NOT_STARTED|IN_PROGRESS|0|1>"
        )
    ] = "NOT_STARTED"
) -> None:

    new_task = task_manager.add_task(name, parse_status(status), desc)

    typer.echo("[ADDED A NEW TASK]\n")
    typer.echo(new_task)

@app.command("delete")
def delete(
    id: Annotated[
        str, typer.Argument(
            help = "Task ID"
        )
    ]
):
    pass

@app.command("list")
def list():
    pass

@app.command("stats")
def stats():
    pass

@app.callback()
def main() -> None:
    """Manage tasks from the command line."""


if __name__ == "__main__":
    app()
