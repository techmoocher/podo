import random

import util
from task import Task, Status


class TaskManager:

    def __init__(self):
        stored_data = util.load_from_json()

        self._tasks: dict[str, Task] = dict()
        for item in stored_data.get("tasks", list()):
            task = Task(item["ID"], item["Name"], Status[item["Status"]],
                        item["Description"])

            self._tasks[task.id] = task

        self._done = stored_data.get("done_count", 0)
        self._not_started = stored_data.get("not_started_count", 0)
        self._in_progress = stored_data.get("in_progress_count", 0)

    def _save(self) -> None:
        util.write_to_json(list(self._tasks.values()),
                           (self._not_started, self._in_progress, self._done))

    def _gen_id(self) -> str:
        new_id = list()

        for _ in range(6):
            type = random.random()
            if type < 0.5:   # 0 -> 9
                new_id.append(chr(random.randint(48, 57)))
            else:           # a -> z
                new_id.append(chr(random.randint(97, 122)))

        new_id = "".join(new_id)
        if new_id in self._tasks:
            return self._gen_id()

        return new_id

    def __contains__(self, target_id: Task):
        return ( target_id in self._tasks )

    def __len__(self):
        return len(self._tasks)

    def add_task(self, name: str, status: int | str | Status = Status.NOT_STARTED,
                 desc: str = "<N/A>") -> None:
        """Create and store a task.

        Args:
            name: Task name, between 1 and 30 characters.
            status: Initial status, either an integer or ``Status`` member.
            desc: Optional description, up to 60 characters.

        Raises:
            ValueError: If the name, description, or status is invalid.
        """

        status = self._parse_status(status)

        if len(name) == 0 or len(name) > 30:
            raise ValueError("Name must be between 1 and 30 characters long.")
        if len(desc) > 60:
            raise ValueError("Description must be below 60 characters long.")

        new_task = Task(self._gen_id(), name, status, desc)
        self._tasks[new_task.id] = new_task

        self._update_stats(None, status)

        self._save()

    def get_task(self, target_id) -> Task:
        """Get a task by its ID."""

        if len(target_id) != 6:
            raise ValueError("Invalid ID. ID must contains 6 characters.")
        if target_id in self._tasks:
            raise ValueError("Invalid ID. There is no such task.")

        return self._tasks[target_id]

    def update_task(self, id: str, new_status: int | str | Status | None = None,
                    new_name: str | None = None, new_desc: str | None = None) -> None:
        """Update one or more fields on an existing task.

        Args:
            id: ID of the task to update.
            new_status (optional): New status, either an integer or `Status` member.
            new_name (optional): New name, between 1 and 30 characters.
            new_desc (optional): New description, up to 60 characters.

        Raises:
            ValueError: If the task ID or any replacement value is invalid.
        """

        if not (new_status and new_name and new_desc):
            return

        if len(id) != 6:
            raise ValueError("Invalid ID. ID must contains 6 characters.")
        if id not in self._tasks:
            raise ValueError("Invalid ID. There is no such task.")

        if new_status:
            new_status = self._parse_status(new_status)
        if new_name and (len(new_name) == 0 or len(new_name) > 30):
            raise ValueError("Name must be between 1 and 30 characters long.")
        if new_desc and len(new_desc) > 60:
            raise ValueError("Description must be below 60 characters long.")

        if new_status:
            old_status = self._tasks[id].status
            self._tasks[id].status = new_status
            self._update_stats(old_status, new_status)
        if new_name:
            self._tasks[id].name = new_name
        if new_desc:
            self._tasks[id].desc = new_desc

        self._save()

    def delete_task(self, target_id):
        """Delete a task and update the corresponding status counter.

        Raises:
            ValueError: If the task ID is invalid or cannot be found.
        """

        if len(target_id) != 6:
            raise ValueError("Invalid ID. ID must contains 6 characters.")
        if target_id not in self._tasks:
            raise ValueError("Invalid ID. There is no such task.")

        self._update_stats(self._tasks[target_id].status, None)
        self._tasks.pop(target_id)

        self._save()

    def _parse_status(self, status: int | str | Status) -> Status:
        if isinstance(status, Status):
            return status

        try:
            return Status(status) if isinstance(status, int) else Status[status]
        except ValueError:
            raise ValueError("Invalid status.")

    def _update_stats(self, old_status: Status | None, new_status: Status | None):
        if old_status == Status.NOT_STARTED:
            self._not_started -= 1
        elif old_status == Status.IN_PROGRESS:
            self._in_progress -= 1
        elif old_status == Status.DONE:
            self._done -= 1

        if new_status == Status.NOT_STARTED:
            self._not_started += 1
        elif new_status == Status.IN_PROGRESS:
            self._in_progress += 1
        elif new_status == Status.DONE:
            self._done += 1
