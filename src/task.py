import random
from enum import Enum
from typing import Any


class Status(Enum):
    NOT_STARTED = 0
    IN_PROGRESS = 1
    DONE        = 2

class Task:

    def __init__(self,name: str, status: int | Status, desc: str):
        """Initialize a new task.

        Args:
            name: Task name, must be between 1 and 30 characters.
            desc: Task description, up to 60 characters.
            status: Task status, either an integer or `Status` member.
        """

        self._id        = self._gen_id()

        self._name      = name
        self._desc      = desc
        self._status    = Status(status)

    def _gen_id(self) -> str:
        new_id = list()

        for _ in range(6):
            type = random.random()
            if type < 0.5:   # 0 -> 9
                new_id.append(chr(random.randint(48, 57)))
            else:           # a -> z
                new_id.append(chr(random.randint(97, 122)))

        return "".join(new_id)

    @property
    def id(self) -> str:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def status(self) -> str:
        return self._status.name

    @property
    def desc(self) -> str:
        return self._desc

    @name.setter
    def name(self, new_name: str) -> None:
        self._name = new_name

    @status.setter
    def set_status(self, new_status: int | Status) -> None:
        self._status = Status(new_status)

    @desc.setter
    def set_desc(self, new_desc: str) -> None:
        self._desc = new_desc

    def export_as_dict(self) -> dict[str,Any]:
        """Return the task as a dictionary for serialization."""

        export = {
            "ID": self._id, "Name": self._name,
            "Status": self._status.name,
            "Description": self._desc
        }

        return export

    def __str__(self) -> str:
        display = [
            f"ID: {self._id}\n",
            f"Name: {self._name}\n",
            f"Status: {self._status.name}\n",
        ]

        if self._desc:
            display.append(f"Description: {self._desc}\n")

        return "".join(display)
