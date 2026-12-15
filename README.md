# podo

**podo** is a simple CLI todo list manager. I made it as a submission to the
[roadmap.sh project](https://roadmap.sh/projects/task-tracker). Hope you find
it useful!

## Installation

Requires Python 3.10 or later.

```bash
git clone https://github.com/techmoocher/podo.git
cd podo
python -m pip install -e .
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Commands

| Command | Description |
| --- | --- |
| `podo new NAME [STATUS] [DESC]` | Create a task. |
| `podo get ID` | Show a task. |
| `podo update ID [OPTIONS]` | Update a task. |
| `podo delete ID [--force]` | Delete a task; prompts unless forced. |
| `podo delete --all` | Delete all tasks; always prompts. |
| `podo list [OPTIONS]` | List tasks, optionally filtered by status. |
| `podo stats` | Show task counts. |
| `podo mark-done ID` | Mark a task done. |
| `podo mark-in-progress ID` | Mark a task in progress. |
| `podo mark-not-started ID` | Mark a task not started. |

Allowed status values are
`NOT_STARTED`, `IN_PROGRESS`, and `DONE` (or `0`, `1`, and `2`).
