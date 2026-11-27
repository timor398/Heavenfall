"""The score after a game: the bare number after the game's "High Score"
sign, the game's word "Score" before it otherwise, and in the language
played. Real memory in the recording "2026-11-27 score" (both new records),
through replay_all."""

import os
import sys
import types
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    from game import language, messages, results


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class ScoreTests(unittest.TestCase):
    def words(self, record, language_now="EN"):
        score = results.Score()
        sign = types.SimpleNamespace(
            find=lambda mem, names: (1, {"T_hiscore": 2}) if record else (None, {}),
            visible=lambda mem, screen, pane: True)
        score.layouts = sign
        now = language.LANGUAGE.now
        language.LANGUAGE.now = lambda mem: language_now
        self.addCleanup(lambda: setattr(language.LANGUAGE, "now", now))
        return score.words(None, 1, 94)

    def test_after_a_new_record_just_the_number(self):
        self.assertEqual(self.words(record=True), "94")

    def test_otherwise_the_games_word_first(self):
        self.assertEqual(self.words(record=False), "Score, 94")
        self.assertEqual(self.words(record=False, language_now="GE"), "Punktzahl, 94")

    def test_the_word_in_every_language(self):
        for lang in ("EN", "FR", "GE", "IT", "SP"):
            self.assertTrue(messages.raw(lang, *results.SCORE), lang)
