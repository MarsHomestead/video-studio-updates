#!/usr/bin/env python3
"""After a batch is trimmed to fit, exactly the items that were sent must be marked as shared."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from _hive_loader import load_hive

hive = load_hive("hive_batch")

WORDS = "alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo lima mike november oscar papa quebec romeo sierra tango".split()


def long_text(i):
    return ("clip %d " % i + " ".join(WORDS[(i + j) % len(WORDS)] for j in range(40)))[:150]


class BatchBookkeepingTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        hive.DB = os.path.join(self.td.name, "video-hive.db")
        self.c = hive.con()

    def tearDown(self):
        self.c.close()
        self.td.cleanup()

    def add(self, i):
        cur = self.c.execute(
            "INSERT INTO hive_item(kind,topic,wrong,right,created) VALUES('lesson',?,?,?,'now')",
            (long_text(i), long_text(i + 100), long_text(i + 200)),
        )
        return cur.lastrowid

    def test_ids_match_lines_when_batch_is_trimmed_and_has_a_repeat(self):
        id_for_line = {}
        first = self.add(1)
        id_for_line[0] = first
        self.add(1)                                   # repeat of item 1: folded into line 0
        for i in range(2, 21):
            id_for_line[len(id_for_line)] = self.add(i)
        lines, ids, dropped, body = hive.build(self.c)
        self.assertLessEqual(len(body.encode()), hive.MAXBODY)
        self.assertLess(len(lines), 20, "test needs a batch big enough to be trimmed")
        for n in range(len(lines)):
            self.assertIn(id_for_line[n], ids, "line %d was sent but its item would not be marked shared" % n)
        for n in range(len(lines), 20):
            self.assertNotIn(id_for_line[n], ids, "item %d was trimmed away but would be marked shared" % n)


if __name__ == "__main__":
    unittest.main()
