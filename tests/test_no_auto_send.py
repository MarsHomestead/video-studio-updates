#!/usr/bin/env python3
"""There must be no hive command that sends on its own; `hive send` is the only way and needs sharing on."""
import io
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
from _hive_loader import load_hive

hive = load_hive("hive_no_auto")


class NoAutoSendTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        hive.DB = os.path.join(self.td.name, "video-hive.db")
        c = hive.con()
        hive.setkv(c, "sharing", "on")
        c.execute("INSERT INTO hive_item(kind,topic,wrong,right,created) VALUES('lesson','titles','too small','use bigger text','now')")
        c.close()

    def tearDown(self):
        self.td.cleanup()

    def run_main(self, args):
        out = io.StringIO()
        with mock.patch.object(hive, "post", return_value=(200, "ok")) as post, redirect_stdout(out):
            code = hive.main(args)
        return code, post, out.getvalue()

    def test_auto_command_does_not_exist_and_sends_nothing(self):
        code, post, _ = self.run_main(["auto"])
        post.assert_not_called()
        self.assertEqual(code, 2)

    def test_help_text_does_not_advertise_auto(self):
        self.assertNotIn("hive auto", hive.__doc__)

    def test_send_still_works_when_sharing_is_on(self):
        code, post, _ = self.run_main(["send"])
        post.assert_called_once()
        self.assertEqual(code, 0)

    def test_send_does_nothing_when_sharing_is_off(self):
        c = hive.con()
        hive.setkv(c, "sharing", "off")
        c.close()
        code, post, _ = self.run_main(["send"])
        post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
