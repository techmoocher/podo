import typer
import unittest
import io, json, tempfile
from pathlib import Path
from contextlib import redirect_stdout

import util
from task import Status, Task
from task_manager import TaskManager


class TestUtil(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.directory = Path(self.temp_dir.name)

    def test_load_from_json_returns_empty_tasks_for_missing_file(self):
        self.assertEqual(
            util.load_from_json(self.directory / "missing.json"),
            {"tasks": []}
        )

    def test_load_from_json_reads_object_and_legacy_task_list(self):
        stored_data = {"tasks": [{"ID": "abc123"}], "done_count": 1}
        object_path = self.directory / "object.json"
        object_path.write_text(json.dumps(stored_data), encoding="utf-8")
        self.assertEqual(util.load_from_json(object_path), stored_data)

        legacy_tasks = [{"ID": "def456"}]
        list_path = self.directory / "legacy.json"
        list_path.write_text(json.dumps(legacy_tasks), encoding="utf-8")
        self.assertEqual(
            util.load_from_json(list_path),
            {"tasks": legacy_tasks}
        )

    def test_load_from_json_surfaces_invalid_json(self):
        filepath = self.directory / "invalid.json"
        filepath.write_text("{", encoding="utf-8")

        with self.assertRaises(json.JSONDecodeError):
            util.load_from_json(filepath)

    def test_write_to_json_creates_parent_and_writes_counts_and_tasks(self):
        filepath = self.directory / "nested" / "data.json"
        task = Task("abc123", "Example", Status.IN_PROGRESS, "Description")

        util.write_to_json([task], (2, 3, 4), filepath)

        with filepath.open("r", encoding="utf-8") as file:
            stored_data = json.load(file)
        self.assertEqual(
            stored_data,
            {
                "not_started_count": 2,
                "in_progress_count": 3,
                "done_count": 4,
                "tasks": [
                    {
                        "ID": "abc123",
                        "Name": "Example",
                        "Status": "IN_PROGRESS",
                        "Description": "Description"
                    }
                ],
            },
        )

    def test_parse_status_accepts_names_and_numeric_values(self):
        self.assertEqual(util.parse_status(" in_progress "), Status.IN_PROGRESS)
        self.assertEqual(util.parse_status("2"), Status.DONE)

    def test_parse_status_rejects_invalid_values(self):
        with self.assertRaisesRegex(typer.BadParameter, "Invalid status"):
            util.parse_status("unknown")

    def test_mark_task_updates_status_and_reports_result(self):
        manager = TaskManager(self.directory / "tasks.json")
        task = manager.add_task("Work item", "")
        output = io.StringIO()

        with redirect_stdout(output):
            util.mark_task(manager, task.id, Status.DONE)

        self.assertEqual(task.status, Status.DONE)
        self.assertEqual(manager.done, 1)
        self.assertIn(f"Marked task {task.id} as DONE", output.getvalue())

    def test_mark_task_reports_missing_task(self):
        manager = TaskManager(self.directory / "tasks.json")
        output = io.StringIO()

        with redirect_stdout(output):
            util.mark_task(manager, "000000", Status.DONE)

        self.assertIn("There is no such task.", output.getvalue())
        self.assertEqual(manager.done, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
