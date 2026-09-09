import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from maze_bench.credentials import load_env_file


class CredentialTests(unittest.TestCase):
    def test_only_selected_keys_are_loaded_without_shell_or_variable_expansion(self):
        with tempfile.TemporaryDirectory() as temporary, patch.dict(os.environ, {}, clear=True):
            path = Path(temporary) / ".env"
            path.write_text("OTHER_API_KEY=private-other\nOPENAI_API_KEY='$(touch forbidden) $HOME' # comment\n")
            self.assertEqual(load_env_file(path, {"OPENAI_API_KEY"}), {"OPENAI_API_KEY"})
            self.assertEqual(os.environ["OPENAI_API_KEY"], "$(touch forbidden) $HOME")
            self.assertNotIn("OTHER_API_KEY", os.environ)
            self.assertFalse((Path(temporary) / "forbidden").exists())

    def test_existing_environment_wins_and_unquoted_comment_is_removed(self):
        with tempfile.TemporaryDirectory() as temporary, patch.dict(os.environ, {"OPENAI_API_KEY": "existing"}, clear=True):
            path = Path(temporary) / ".env"
            path.write_text("OPENAI_API_KEY=file-key\nexport OPENAI_MODEL = test-model # description\n")
            load_env_file(path, {"OPENAI_API_KEY", "OPENAI_MODEL"})
            self.assertEqual(os.environ["OPENAI_API_KEY"], "existing")
            self.assertEqual(os.environ["OPENAI_MODEL"], "test-model")

    def test_bad_quote_error_does_not_echo_value(self):
        with tempfile.TemporaryDirectory() as temporary, patch.dict(os.environ, {}, clear=True):
            path = Path(temporary) / ".env"
            path.write_text("OPENAI_API_KEY='sensitive-value\n")
            with self.assertRaisesRegex(ValueError, "line 1") as raised:
                load_env_file(path, {"OPENAI_API_KEY"})
            self.assertNotIn("sensitive-value", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
