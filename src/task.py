from enum import Enum
from typing import Any


class Status(Enum):
    NOT_STARTED = -1
    IN_PROGRESS = 0
    DONE        = 1

class Task:

    def __init__(self, id: str, name: str, status: int | Status, desc: str):
        """Initialize a new task.

        Args:
            name: Task name, must be between 1 and 30 characters.
            desc: Task description, up to 60 characters.
            status: Task status, either an integer or ``Status`` member.
        """

        self._id        = id
        self._name      = name
        self._desc      = desc
        self._status    = Status(status)

    def get_id(self) -> str:
        """Return the task ID."""

        return self._id

    def get_name(self) -> str:
        """Return the task name."""

        return self._name

    def get_status(self) -> str:
        """Return the task status."""
    
        return self._status.name

    def get_desc(self) -> str:
        """Return the task description."""

        return self._desc

    def set_name(self, new_name: str) -> None:
        """Update the task name.

        Args:
            new_name: Replacement name, between 1 and 30 characters.
        """

        self._name = new_name

    def set_status(self, new_status: int | Status) -> None:
        """Update the task status using an integer or ``Status`` member.

        Args:
            new_status: Status value: -1, 0, 1, or the corresponding enum member.
        """

        self._status = Status(new_status)

    def set_desc(self, new_desc: str) -> None:
        """Update the task description.

        Args:
            new_desc: Replacement description, up to 60 characters.
        """
    
        self._desc = new_desc

    def export_as_dict(self) -> dict[str, Any]:
        """Return the task as a dictionary suitable for serialization."""
        result = {
            "ID":           self._id,
            "Name":         self._name,
            "Status":       self._status.name,
            "Description":  self._desc
        }

        return result

    def __str__(self) -> str:
        display = (
            f"ID: {self._id}\n"
            f"Name: {self._name}\n"
            f"Status: {self._status.name}"
        )

        if self._desc != "":
            display += ('\n' + f"Description: {self._desc}")

        return display
