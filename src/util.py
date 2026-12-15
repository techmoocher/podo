import json, typer
from pathlib import Path

from task import Status


DEFAULT_FILEPATH = Path.home() / ".podo" / "data.json"

def load_from_json(filepath: str | Path = DEFAULT_FILEPATH) -> dict:
    try:
        with Path(filepath).open("r", encoding="utf-8") as file:
            stored_data = json.load(file)
            if isinstance(stored_data, list):
                return { "tasks": stored_data }

            return stored_data

    except FileNotFoundError:
        return { "tasks": [] }

def write_to_json(data: list, count_stats: tuple[int, int, int],
                  filepath: str | Path = DEFAULT_FILEPATH) -> None:

    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    serialized_data = {
        "not_started_count": count_stats[0],
        "in_progress_count": count_stats[1],
        "done_count": count_stats[2],
        "tasks": [ item.export_as_dict() for item in data ]
    }

    with filepath.open("w", encoding="utf-8") as file:
        json.dump(serialized_data, file, indent=2)

def parse_status(value: str) -> Status:
    value = value.strip().upper()

    try:
        return Status[value]
    except KeyError:
        try:
            return Status(int(value))
        except (ValueError, TypeError) as error:
            raise typer.BadParameter(
                "Invalid status. Accepting NOT_STARTED, IN_PROGRESS, DONE, 0, 1, or 2."
            ) from error

def mark_task(task_manager, id: str, status: Status) -> None:
    try:
        status = Status(status)
        task_manager.update_task(id, new_status=status)
        typer.echo(f"\n[SUCCESS] Marked task {id} as {status.name.replace('_', ' ')}")
    except ValueError as err:
        typer.echo(err)
