import unittest
import json, os, tempfile
from typer.testing import CliRunner

import main
from task import Status
from task_manager import TaskManager


class TestMain(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.filepath = os.path.join(self.temp_dir.name, "tasks.json")
        with open(self.filepath, "w", encoding="utf-8") as file:
            json.dump({"tasks": []}, file)

        self.previous_task_manager = main.task_manager
        self.addCleanup(
            setattr, main, "task_manager", self.previous_task_manager
        )
        self.manager = TaskManager(self.filepath)
        main.task_manager = self.manager
        self.runner = CliRunner()

    def test_new_task_uses_default_status_and_description(self):
        result = self.runner.invoke(main.app, ["new", "Write tests"])

        self.assertEqual(result.exit_code, 0)
        self.assertIn("[ADDED A NEW TASK]", result.output)
        self.assertIn("Status: NOT_STARTED", result.output)
        self.assertIn("Description: <N/A>", result.output)
        self.assertEqual(len(self.manager), 1)

    def test_new_task_accepts_status_and_description_arguments(self):
        result = self.runner.invoke(
            main.app, ["new", "Ship feature", "DONE", "Ready to release"]
        )

        self.assertEqual(result.exit_code, 0)
        self.assertIn("Status: DONE", result.output)
        self.assertIn("Description: Ready to release", result.output)
        self.assertEqual(self.manager.done, 1)

    def test_get_task_shows_task_and_reports_unknown_id(self):
        task = self.manager.add_task("Existing", "")

        found = self.runner.invoke(main.app, ["get", task.id])
        missing = self.runner.invoke(main.app, ["get", "000000"])

        self.assertEqual(found.exit_code, 0)
        self.assertIn("Name: Existing", found.output)
        self.assertEqual(missing.exit_code, 0)
        self.assertIn("There is no such task.", missing.output)

    def test_update_requires_a_field_and_updates_requested_fields(self):
        task = self.manager.add_task("Original", "")

        unchanged = self.runner.invoke(main.app, ["update", task.id])
        updated = self.runner.invoke(
            main.app,
            [
                "update", task.id, "--name", "Renamed",
                "--status", "DONE", "--desc", "Finished",
            ],
        )

        self.assertIn("There is nothing to update.", unchanged.output)
        self.assertEqual(task.name, "Renamed")
        self.assertEqual(task.status, Status.DONE)
        self.assertEqual(task.desc, "Finished")
        self.assertIn("[UPDATED A TASK]", updated.output)

    def test_delete_requires_confirmation_unless_forced(self):
        task = self.manager.add_task("Keep me", "")

        declined = self.runner.invoke(
            main.app, ["delete", task.id], input="n\n"
        )
        self.assertEqual(declined.exit_code, 0)
        self.assertIn("Nothing was deleted.", declined.output)
        self.assertIn(task.id, self.manager)

        deleted = self.runner.invoke(
            main.app, ["delete", task.id, "--force"]
        )
        self.assertEqual(deleted.exit_code, 0)
        self.assertIn("[DELETED A TASK]", deleted.output)
        self.assertNotIn(task.id, self.manager)

    def test_delete_all_requires_confirmation_and_then_clears_tasks(self):
        self.manager.add_task("First", "")
        self.manager.add_task("Second", "")

        declined = self.runner.invoke(main.app, ["delete", "--all"], input="n\n")
        self.assertIn("Nothing was deleted.", declined.output)
        self.assertEqual(len(self.manager), 2)

        deleted = self.runner.invoke(
            main.app, ["delete", "--all", "--force"], input="y\n"
        )
        self.assertEqual(deleted.exit_code, 0)
        self.assertIn("2 tasks were deleted.", deleted.output)
        self.assertEqual(len(self.manager), 0)

    def test_list_filters_tasks_by_status(self):
        self.manager.add_task("Finished", "", Status.DONE)
        self.manager.add_task("Active", "", Status.IN_PROGRESS)
        self.manager.add_task("Waiting", "", Status.NOT_STARTED)

        all_tasks = self.runner.invoke(main.app, ["list"])
        done_tasks = self.runner.invoke(main.app, ["list", "--done"])

        self.assertIn("Finished", all_tasks.output)
        self.assertIn("Active", all_tasks.output)
        self.assertIn("Waiting", all_tasks.output)
        self.assertIn("Finished", done_tasks.output)
        self.assertNotIn("Active", done_tasks.output)
        self.assertNotIn("Waiting", done_tasks.output)

    def test_stats_displays_empty_and_current_counts(self):
        empty_stats = self.runner.invoke(main.app, ["stats"])
        self.assertIn("no task to inspect yet", empty_stats.output)

        self.manager.add_task("Finished", "", Status.DONE)
        self.manager.add_task("Active", "", Status.IN_PROGRESS)
        self.manager.add_task("Waiting", "", Status.NOT_STARTED)

        stats = self.runner.invoke(main.app, ["stats"])
        self.assertIn("DONE       \t1", stats.output)
        self.assertIn("IN PROGRESS\t1", stats.output)
        self.assertIn("NOT STARTED\t1", stats.output)

    def test_mark_commands_change_task_status(self):
        task = self.manager.add_task("Work item", "")

        for command, status in (
            ("mark-done", Status.DONE),
            ("mark-in-progress", Status.IN_PROGRESS),
            ("mark-not-started", Status.NOT_STARTED),
        ):
            with self.subTest(command=command):
                result = self.runner.invoke(main.app, [command, task.id])
                self.assertEqual(result.exit_code, 0)
                self.assertEqual(task.status, status)
                self.assertIn("[SUCCESS]", result.output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
