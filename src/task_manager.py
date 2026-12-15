import random
from pathlib import Path

import util
from task import Task, Status

class TaskManager:

    def __init__(self, filepath: str | Path = util.DEFAULT_FILEPATH):
        self._filepath = Path(filepath)
        stored_data = util.load_from_json(self._filepath)

        self._tasks: dict[str, Task] = dict()

        self._max_name_size = 0
        self._max_desc_size = 0
        self._max_status_size = 0

        for item in stored_data.get("tasks", list()):
            task = Task(item["ID"], item["Name"], Status[item["Status"]],
                        item["Description"])

            self._tasks[task.id] = task
            self._update_max_sizes(
                new_sizes=(len(task.name), len(task.desc), len(task.status.name))
            )

        self._done = stored_data.get("done_count", 0)
        self._not_started = stored_data.get("not_started_count", 0)
        self._in_progress = stored_data.get("in_progress_count", 0)

    def _save(self) -> None:
        util.write_to_json(list(self._tasks.values()),
                           (self._not_started, self._in_progress, self._done),
                           self._filepath)

    def __contains__(self, target_id: Task):
        return ( target_id in self._tasks )

    def __len__(self):
        return len(self._tasks)

    def add_task(self, name: str, desc: str,
                 status: int | str | Status = Status.NOT_STARTED) -> Task:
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
            raise ValueError("Name must be 30 characters or below.")
        if len(desc) > 60:
            raise ValueError("Description must be 60 characters or below.")

        new_task = Task(self._gen_id(), name, status, desc)
        self._tasks[new_task.id] = new_task

        self._update_max_sizes(
            new_sizes=(
                len(new_task.name),
                len(new_task.desc),
                len(new_task.status.name),
            )
        )
        self._update_stats(None, status)

        self._save()

        return new_task

    def get_task(self, target_id) -> Task:
        """Get a task by its ID."""

        if len(target_id) != 6:
            raise ValueError("Invalid ID. ID must contains 6 characters.")
        if target_id not in self._tasks:
            raise ValueError("Invalid ID. There is no such task.")

        return self._tasks[target_id]

    def update_task(self, id: str, new_name: str = "",
                    new_status: int | str | Status | None = None,
                    new_desc: str = "") -> Task:
        """Update one or more fields on an existing task.

        Args:
            id: ID of the task to update.
            new_status (optional): New status, either an integer or `Status` member.
            new_name (optional): New name, between 1 and 30 characters.
            new_desc (optional): New description, up to 60 characters.

        Raises:
            ValueError: If the task ID or any replacement value is invalid.
        """

        if not id:
            raise ValueError("ID cannot be empty.")
        if len(id) != 6:
            raise ValueError("ID must contains 6 characters.")
        if id not in self._tasks:
            raise ValueError("There is no such task.")

        if new_name and len(new_name) > 30:
            raise ValueError("Name must be 30 characters or below.")
        if new_desc and len(new_desc) > 60:
            raise ValueError("Name must be 60 characters or below.")
        
        task = self._tasks[id]
        old_sizes = ( len(task.name), len(task.desc), len(task.status.name) )

        if new_status is not None and str(new_status):
            old_status = task.status
            new_status = self._parse_status(new_status)
            task.status = new_status
            self._update_stats(old_status, new_status)
        if new_name:
            task.name = new_name
        if new_desc:
            task.desc = new_desc

        new_sizes = ( len(task.name), len(task.desc), len(task.status.name) )
        self._update_max_sizes(old_sizes, new_sizes)
        self._save()

        return task

    def delete_task(self, target_id) -> Task:
        """Delete a task and update the corresponding stats.

        Raises:
            ValueError: If the task ID is invalid or cannot be found.
        """

        if len(target_id) != 6:
            raise ValueError("Invalid ID. ID must contains 6 characters.")
        if target_id not in self._tasks:
            raise ValueError("Invalid ID. There is no such task.")

        task = self._tasks[target_id]
        old_sizes = ( len(task.name), len(task.desc), len(task.status.name) )
        self._update_stats(task.status, None)
        removed = self._tasks.pop(target_id)

        self._update_max_sizes(old_sizes=old_sizes)
        self._save()

        return removed

    def delete_all(self) -> int:
        """Delete all tasks."""

        count = len(self._tasks)
        self._tasks.clear()

        self._done = self._in_progress = self._not_started = 0
        self._max_name_size = self._max_desc_size = self._max_status_size = 0

        self._save()

        return count

    def list_tasks(self,
                   done: bool = False, in_progress: bool = False,
                   not_started: bool = False) -> str:
        """Return a table of tasks.

        Args:
            done: Include tasks with the DONE status.
            in_progress: Include tasks with the IN_PROGRESS status.
            not_started: Include tasks with the NOT_STARTED status.
        """

        id_size = 4 if len(self._tasks) == 0 else 8
        name_size = max(self._max_name_size, len("TASK NAME")) + 2
        desc_size = max(self._max_desc_size, len("TASK DESCRIPTION")) + 2
        status_size = max(self._max_status_size, len("TASK STATUS")) + 2

        display = [
            f"|{'ID':^{id_size}}",
            f"|{'TASK NAME':^{name_size}}",
            f"|{'TASK STATUS':^{status_size}}",
            f"|{'TASK DESCRIPTION':^{desc_size}}|\n"
        ]

        display.append(
            f"|{'='*id_size}"
            f"|{'='*name_size}"
            f"|{'='*status_size}"
            f"|{'='*desc_size}|\n"
        )

        for task in self._tasks.values():
            if ((done and task.status == Status.DONE)
                or (in_progress and task.status == Status.IN_PROGRESS)
                or (not_started and task.status == Status.NOT_STARTED)
                or not (done or in_progress or not_started)
            ):
                display.append(
                    f"|{task.id:^{id_size}}"
                    f"|{task.name:^{name_size}}"
                    f"|{task.status.name:^{status_size}}"
                    f"|{task.desc:^{desc_size}}|\n"
                )

        display.append(
            f"\nSummary: {self.done} DONE - "
            f"{self.in_progress} IN PROGRESS - {self.not_started} NOT STARTED\n"
        )

        return "".join(display)

    @property
    def done(self):
        return self._done

    @property
    def in_progress(self):
        return self._in_progress

    @property
    def not_started(self):
        return self._not_started

    def _parse_status(self, status: int | str | Status) -> Status:
        if isinstance(status, Status):
            return status

        try:
            return Status(status) if isinstance(status, int) else Status[status]
        except ValueError:
            raise ValueError("Invalid status.")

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

    def _update_max_sizes(self,
        old_sizes: tuple[int, int, int] | None = None,
        new_sizes: tuple[int, int, int] | None = None,
    ) -> None:

        max_sizes = [
            self._max_name_size,
            self._max_desc_size,
            self._max_status_size,
        ]
        recalculate = [False, False, False]

        for idx, max_size in enumerate(max_sizes):
            old_size = old_sizes[idx] if old_sizes is not None else None
            new_size = new_sizes[idx] if new_sizes is not None else None

            if new_size is not None and new_size > max_size:
                max_sizes[idx] = new_size
            elif (old_size is not None
                    and old_size == max_size
                    and (new_size is None or new_size < old_size)
            ):
                recalculate[idx] = True

        if any(recalculate):
            recalculated = [0, 0, 0]
            for task in self._tasks.values():
                sizes = ( len(task.name), len(task.desc), len(task.status.name) )
                for idx, need_recalculate in enumerate(recalculate):
                    if need_recalculate:
                        recalculated[idx] = max(
                            recalculated[idx], sizes[idx]
                        )

            for idx, need_recalculate in enumerate(recalculate):
                if need_recalculate:
                    max_sizes[idx] = recalculated[idx]

        (self._max_name_size, self._max_desc_size, self._max_status_size) = max_sizes
