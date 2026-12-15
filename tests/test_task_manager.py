import unittest
import json, os

from task import Task, Status
from task_manager import TaskManager

class TestTaskManager(unittest.TestCase):

    def setUp(self):
        self.filepath = os.path.join(
            os.path.dirname(__file__),
            f"task_manager_test_{os.getpid()}_{id(self)}.json",
        )

        def remove_test_file():
            if os.path.exists(self.filepath):
                os.remove(self.filepath)

        self.addCleanup(remove_test_file)
        with open(self.filepath, "w", encoding="utf-8") as file:
            file.write('{"tasks": []}')

        self.manager = TaskManager(self.filepath)

    def _check_task(self, target: Task, expected: tuple):
        self.assertEqual(target.id, expected[0])
        self.assertEqual(target.name, expected[1])
        self.assertEqual(target.status, expected[2])
        self.assertEqual(target.desc, expected[3])

    def test_max_sizes_follow_add_update_and_delete(self):
        longest_task = self.manager.add_task(
            "long name", "long description", status=Status.NOT_STARTED
        )
        short_task = self.manager.add_task("x", "", status=Status.DONE)

        self.assertEqual(self.manager._max_name_size, len("long name"))
        self.assertEqual(self.manager._max_desc_size, len("long description"))
        self.assertEqual(self.manager._max_status_size, len("NOT_STARTED"))

        self.manager.update_task(
            short_task.id,
            new_name="longer task name",
            new_desc="longer description",
            new_status=Status.IN_PROGRESS
        )
        self.assertEqual(self.manager._max_name_size, len("longer task name"))
        self.assertEqual(self.manager._max_desc_size, len("longer description"))
        self.assertEqual(self.manager._max_status_size, len("IN_PROGRESS"))

        self.manager.update_task(
            short_task.id, new_name="x", new_desc="", new_status=Status.DONE
        )
        self.assertEqual(short_task.desc, "longer description")
        self.assertEqual(self.manager._max_name_size, len("long name"))
        self.assertEqual(self.manager._max_desc_size, len("longer description"))
        self.assertEqual(self.manager._max_status_size, len("NOT_STARTED"))

        self.manager.update_task(short_task.id, new_desc="short")
        self.assertEqual(self.manager._max_desc_size, len("long description"))

        self.manager.delete_task(longest_task.id)
        self.assertEqual(self.manager._max_name_size, len("x"))
        self.assertEqual(self.manager._max_desc_size, len("short"))
        self.assertEqual(self.manager._max_status_size, len("DONE"))

    def _assert_invalid_update_preserves_state(self, **update):
        task = self.manager.add_task("unchanged", "keep this", Status.NOT_STARTED)
        task_state = (task.name, task.status, task.desc)
        counts = (
            self.manager.not_started,
            self.manager.in_progress,
            self.manager.done
        )
        max_sizes = (
            self.manager._max_name_size,
            self.manager._max_desc_size,
            self.manager._max_status_size
        )
        with open(self.filepath, "r", encoding="utf-8") as file:
            saved_data = json.load(file)

        with self.assertRaises(ValueError):
            self.manager.update_task(task.id, new_status=Status.DONE, **update)

        self.assertEqual((task.name, task.status, task.desc), task_state)
        self.assertEqual(
            (
                self.manager.not_started,
                self.manager.in_progress,
                self.manager.done
            ),
            counts
        )
        self.assertEqual(
            (
                self.manager._max_name_size,
                self.manager._max_desc_size,
                self.manager._max_status_size
            ),
            max_sizes
        )
        with open(self.filepath, "r", encoding="utf-8") as file:
            self.assertEqual(json.load(file), saved_data)

    def test_invalid_name_does_not_partially_update_task(self):
        self._assert_invalid_update_preserves_state(new_name="x" * 31)

    def test_invalid_description_does_not_partially_update_task(self):
        self._assert_invalid_update_preserves_state(new_desc="x" * 61)

    def test_list_tasks_filters_statuses_and_includes_separator(self):
        self.manager.add_task("done-task", "", status=Status.DONE)
        self.manager.add_task("active-task", "", status=Status.IN_PROGRESS)
        self.manager.add_task("waiting-task", "", status=Status.NOT_STARTED)

        all_tasks = self.manager.list_tasks()
        self.assertIn("done-task", all_tasks)
        self.assertIn("active-task", all_tasks)
        self.assertIn("waiting-task", all_tasks)
        self.assertIn("====", all_tasks)

        selected_tasks = self.manager.list_tasks(done=True, in_progress=True)
        self.assertIn("done-task", selected_tasks)
        self.assertIn("active-task", selected_tasks)
        self.assertNotIn("waiting-task", selected_tasks)

    def test_delete_all_resets_and_persists_empty_state(self):
        self.manager.add_task("first", "some description", status=Status.DONE)
        self.manager.add_task(
            "second", "another description", status=Status.IN_PROGRESS
        )

        self.assertEqual(self.manager.delete_all(), 2)
        self.assertEqual(len(self.manager), 0)
        self.assertEqual(self.manager._done, 0)
        self.assertEqual(self.manager._in_progress, 0)
        self.assertEqual(self.manager._not_started, 0)
        self.assertEqual(self.manager._max_name_size, 0)
        self.assertEqual(self.manager._max_desc_size, 0)
        self.assertEqual(self.manager._max_status_size, 0)

        reloaded_manager = TaskManager(self.filepath)
        self.assertEqual(len(reloaded_manager), 0)

    def test_status_counts_track_changes_and_load_saved_counts(self):
        not_started_task = self.manager.add_task(
            "waiting", "", status=Status.NOT_STARTED
        )
        in_progress_task = self.manager.add_task(
            "active", "", status=Status.IN_PROGRESS
        )
        self.manager.add_task("done", "", status=Status.DONE)

        self.assertEqual(
            (self.manager.not_started, self.manager.in_progress, self.manager.done),
            (1, 1, 1)
        )

        self.manager.update_task(not_started_task.id, new_status=Status.DONE)
        self.manager.delete_task(in_progress_task.id)
        self.assertEqual(
            (self.manager.not_started, self.manager.in_progress, self.manager.done),
            (0, 0, 2)
        )

        with open(self.filepath, "r+", encoding="utf-8") as file:
            stored_data = json.load(file)
            stored_data["not_started_count"] = 2
            stored_data["in_progress_count"] = 1
            stored_data["done_count"] = 0
            file.seek(0)
            json.dump(stored_data, file)
            file.truncate()

        reloaded_manager = TaskManager(self.filepath)
        self.assertEqual(
            (reloaded_manager.not_started, reloaded_manager.in_progress,
             reloaded_manager.done),
            (2, 1, 0)
        )

    def test_initializing_task(self):
        status_tests = [ Status.NOT_STARTED, Status.IN_PROGRESS, Status.DONE ]

        for status in status_tests:
            test = ("testme", "test podo", status, "test podo for prod")
            new_task = Task(test[0], test[1], status, test[3])
            self._check_task(new_task, test)


if __name__ == "__main__":
    unittest.main(verbosity=2)
