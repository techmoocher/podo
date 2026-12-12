import util
from task import *


class TaskManager:

    def __init__(self):
        stored_data = util.load_from_json()
        stored_tasks = stored_data.get("tasks", [])

        self._tasks: list[Task] = [
            Task(
                item["ID"],
                item["Name"],
                Status[item["Status"]],
                item.get("Description", "")
            )
            for item in stored_tasks
        ]

        self._not_started = 0
        self._in_progress = 0
        self._done = 0

        for task in self._tasks:
            self._update_status_counts(None, Status[task.get_status()])

    def _save(self) -> None:
        util.write_to_json(self._tasks, self._not_started,
                           self._in_progress, self._done)

    def _search_task(self, id):
        start = 0
        end = len(self._tasks) - 1

        while start <= end:
            mid = start + (end - start) // 2

            if self._tasks[mid].id == id:
                return mid
            elif self._tasks[mid].id > id:
                end = mid - 1
            else:
                start = mid + 1

        return -1

    def _normalize_status(self, status: int | Status) -> Status:
        try:
            return Status(status)
        except ValueError as error:
            raise ValueError("Invalid status.") from error

    def _update_status_counts(
        self,
        old_status: Status | None,
        new_status: Status | None
    ):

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

    def _get_task(self, id) -> int:
        if len(id) > 6:
            raise ValueError("ID cannot be longer than 6 characters.")
        
        task_idx = self._search_task(id)
        if task_idx == -1:
            raise ValueError("Invalid ID. Task cannot be found.")

        return task_idx


    def add_task(self, name: str, status: int | Status = Status.NOT_STARTED,
                 desc: str = "") -> Task:
        """Create and store a task in ID order.

        Args:
            name: Task name, between 1 and 30 characters.
            status: Initial status, either an integer or ``Status`` member.
            desc: Optional description, up to 60 characters.

        Raises:
            ValueError: If the name, description, or status is invalid.
        """

        status = self._normalize_status(status)
        if status == Status.DONE:
            raise ValueError("Invalid status.")
        if len(name) == 0 or len(name) > 30:
            raise ValueError("Name must be between 1 and 30 characters long.")
        if len(desc) > 60:
            raise ValueError("Description must be below 60 characters long.")

        new_task_id = self._gen_id()
        new_task = Task(new_task_id, name, status, desc)
        for i in range(len(self._tasks)):
            if new_task_id > self._tasks[i].get_id():
                continue

            self._tasks.insert(i, new_task)
            break
        else:
            self._tasks.append(new_task)

        if status == Status.NOT_STARTED:
            self._not_started += 1
        elif status == Status.IN_PROGRESS:
            self._in_progress += 1

        self._save()

        return new_task

    def get_task(self, id) -> Task | None:
        try:
            task = self._tasks[self._get_task(id)]
        except ValueError:
            return None

        return task

    def update_task(self, id: str, new_status: int | Status | None = None,
                    new_name: str | None = None, new_desc: str | None = None) -> None:
        """Update one or more fields on an existing task.

        Args:
            id: ID of the task to update.
            new_status: Replacement status, either an integer or ``Status`` member.
            new_name: Replacement name, between 1 and 30 characters.
            new_desc: Replacement description, up to 60 characters.

        Raises:
            ValueError: If the task ID or any replacement value is invalid.
        """

        if not (new_status and new_name and new_desc):
            return

        if len(id) > 6:
            raise ValueError("ID cannot be longer than 5 characters.")
        if new_status is not None:
            new_status = self._normalize_status(new_status)
        if new_name is not None and (len(new_name) == 0 or len(new_name) > 30):
            raise ValueError("Name must be between 1 and 30 characters long.")
        if new_desc is not None and len(new_desc) > 60:
            raise ValueError("Description must be below 60 characters long.")

        task = self._get_task(id)
        old_status = Status[self._tasks[task].status()]

        if new_status is not None:
            self._tasks[task].set_status(new_status)
            self._update_status_counts(old_status, Status(new_status))
        if new_name is not None:
            self._tasks[task].set_name(new_name)
        if new_desc is not None:
            self._tasks[task].set_desc(new_desc)

        self._save()

    def delete_task(self, id):
        """Delete a task and update the corresponding status counter.

        Raises:
            ValueError: If the task ID is invalid or cannot be found.
        """

        if len(id) > 5:
            raise ValueError("ID cannot be longer than 5 characters.")

        task = self._search_task(id)
        if task == -1:
            raise ValueError("Invalid ID. Task cannot be found.")

        self._update_status_counts(
            Status[self._tasks[task].get_status()],
            None
        )
        del self._tasks[task]

        self._save()

    def update_status(self, id, new_status: int | Status):
        """Update the status of an existing task."""

        try:
            new_status = Status(new_status)
        except (ValueError, NameError, AttributeError):
            raise ValueError("Invalid status.")

        task = self._get_task(id)
        old_status = Status[self._tasks[task].get_status()]

        self._tasks[task].set_status(Status(new_status))
        self._update_status_counts(old_status, Status(new_status))
