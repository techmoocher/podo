import unittest

from task import Task, Status
from task_manager import TaskManager

class TestTaskManager(unittest.TestCase):

    def _check_task(self, target: Task, expected: tuple):
        self.assertEqual(target.id, expected[0])
        self.assertEqual(target.name, expected[1])
        self.assertEqual(target.status, expected[2])
        self.assertEqual(target.desc, expected[3])

    def test_initializing_task(self):
        status_tests = [ Status.NOT_STARTED, Status.IN_PROGRESS, Status.DONE ]

        for status in status_tests:
            test = ("testme", "test podo", status, "test podo for prod")

            new_task = Task(test[0], test[1], status, test[3])

            self._check_task(new_task, test)


if __name__ == "__main__":
    unittest.main(verbosity=2)
