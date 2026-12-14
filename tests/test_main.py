import unittest

from typer.testing import CliRunner

import main


class TestDeleteCommand(unittest.TestCase):

    def test_declining_confirmation_does_not_delete_task(self):
        runner = CliRunner()
        result = runner.invoke(main.app, ["delete", "abcdef"], input="n\n")

        self.assertEqual(result.exit_code, 0)
        self.assertIn("Nothing was deleted.", result.output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
