#!/usr/bin/env python3
"""The privacy filter must stop real secrets without mangling ordinary video-editing phrases."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from _hive_loader import load_hive

hive = load_hive("hive_privacy")


def survives(text):
    cleaned = hive.clean(text)
    return cleaned, not hive.STILL_PRIVATE.search(cleaned)


class PrivacyFilterTests(unittest.TestCase):
    def test_hyphenated_workflow_phrase_is_kept(self):
        text = "image-to-video-generation-workflow-settings-for-reels"
        self.assertEqual(hive.clean(text), text)

    def test_snake_case_preset_name_is_kept(self):
        text = "a_very_long_snake_case_name_for_a_preset_here"
        self.assertEqual(hive.clean(text), text)

    def test_slash_separated_editing_words_are_kept(self):
        text = "use cut/trim/fade for transitions"
        self.assertEqual(hive.clean(text), text)

    def test_real_secrets_are_still_removed(self):
        samples = [
            "ghp_abcdefghijklmnopqrstuvwxyz0123456789",
            "sk-abcdefghijklmnopqrstuvwx",
            "0123456789abcdef0123456789abcdef",
            "123e4567-e89b-12d3-a456-426614174000",
            "aB3dE5gH7jK9mN1pQ3sT5vW7yZ2bC4",
            "password: hunter2",
            "me@example.com",
            "see https://example.com/page",
            "saved in ~/videos/project/final.mp4",
        ]
        for s in samples:
            cleaned, ok = survives(s)
            self.assertNotEqual(cleaned, s, s)
            self.assertTrue(ok, "still private after cleaning: %r -> %r" % (s, cleaned))
            for bad in ("hunter2", "example.com", "ghp_", "sk-ab", "426614174000", "final.mp4"):
                self.assertNotIn(bad, cleaned)


if __name__ == "__main__":
    unittest.main()
