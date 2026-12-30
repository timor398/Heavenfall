"""The score after a game: the bare number after the game's "High Score"
sign, the game's word "Score" before it otherwise, and in the language
played."""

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
    from verticalblank.memory import Memory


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
        if "GE" in messages.FOLDERS.values():
            self.assertEqual(self.words(record=False, language_now="GE"), "Punktzahl, 94")

    def test_only_once_it_has_counted_up(self):
        self.addCleanup(setattr, results.layers, "screens", results.layers.screens)
        results.layers.screens = lambda mem: [0x1000]
        score = results.Score()
        score.words = lambda mem, screen, points: points

        def at(shown, final):
            gauge = bytearray(0x100)
            gauge[:4] = results.GAUGE.to_bytes(4, "little")
            gauge[results.SHOWN:results.SHOWN + 8] = shown.to_bytes(4, "little") + final.to_bytes(4, "little")
            return score(Memory([(0x1000, bytes(gauge))]))
        self.assertEqual([at(0, 0), at(5000, 9190), at(9190, 9190)], [None, None, 91])

    def test_the_word_in_every_language(self):
        for lang in messages.FOLDERS.values():
            self.assertTrue(messages.raw(lang, *results.SCORE), lang)
