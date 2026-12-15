#!/usr/bin/env python3
"""The hive client must keep its notebook out of the creator's private memory file."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from _hive_loader import load_hive

hive = load_hive("hive_default_db")


class DefaultDbTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.home = self.td.name
        self.brain = os.path.join(self.home, "memory", "video-brain.db")
        os.makedirs(os.path.dirname(self.brain), exist_ok=True)
        Path(self.brain).write_bytes(b"")
        self._env = {k: os.environ.get(k) for k in ("HOME", "HIVE_DB")}
        os.environ["HOME"] = self.home
        os.environ.pop("HIVE_DB", None)

    def tearDown(self):
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.td.cleanup()

    def test_default_db_does_not_use_brain_file(self):
        path = hive.default_db()
        self.assertEqual(path, os.path.join(self.home, "hive-mind", "video-hive.db"))
        self.assertNotEqual(os.path.realpath(path), os.path.realpath(self.brain))
        self.assertTrue(os.path.isdir(os.path.dirname(path)), "hive-mind folder should be created")

    def test_hive_db_env_still_wins(self):
        os.environ["HIVE_DB"] = os.path.join(self.home, "elsewhere.db")
        self.assertEqual(hive.default_db(), os.environ["HIVE_DB"])


if __name__ == "__main__":
    unittest.main()
