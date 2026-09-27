import typer
from typing import Annotated

from task import Task, Status
from task_manager import TaskManager


app = typer.Typer(
    name = "podo",
    rich_markup_mode = None
)

HELP = (
    """
    Commands:
        - new_task  ('n'):  Create a new task
        - del_task  ('d'):  Delete a task
        - list      ('l'):  List all tasks
        - list_done ('ld'): List all tasks that are DONE
        - list_inprogress ('li'): List all tasks that are IN_PROGRESS
        - list_notstarted ('ln'): List all tasks that are NOT_STARTED
    """
)

task_manager = TaskManager()

# def main():
#     print(
#         """
#         Welcome to Podo!
#         Type 'help' or 'h' for more information."""
#     )
#     cmd = input("podo >>> ").strip()

#     if cmd == 'help' or cmd == 'h':
#         print(HELP)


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
        Status, typer.Argument(
            help = "Task status [NOT_STARTED, IN_PROGRESS, DONE] or [-1, 0, 1]"
        )
    ] = Status.NOT_STARTED
) -> None:

    new_task = task_manager.add_task(name, status, desc)

    print("Added a new task:")
    print(new_task)



if __name__ == "__main__":
    app()
