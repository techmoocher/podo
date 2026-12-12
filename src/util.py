import json
from pathlib import Path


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

def write_to_json(data: list,
                  not_started_count: int, in_progress_count: int, done_count: int,
                  filepath: str | Path = DEFAULT_FILEPATH) -> None:

    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    serialized_data = {
        "not_started_count": not_started_count,
        "in_progress_count": in_progress_count,
        "done_count": done_count,
        "tasks": [ item.export_as_dict() for item in data ]
    }

    with filepath.open("w", encoding="utf-8") as file:
        json.dump(serialized_data, file, indent=2)
