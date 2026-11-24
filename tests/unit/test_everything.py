"""The general reader on real memory copies (recordings, not in git), and the
game's text codes. The copies are skipped if they aren't there."""

import os
import pickle
import sys
import types
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = os.path.exists(paths.GAME)
STATES = os.path.join(paths.RECORDINGS, "2026-11-24 states")
if HAVE_GAME:
    import system
    from game import panes
    from retroaccess import systems
    from retroaccess.memory import LiveMemory
    from retroaccess.runner import Context, step
    from screens.everything import Everything

LINEAR = 0x30000000


def copy(name, changes=()):
    with open(os.path.join(STATES, name), "rb") as f:
        saved = {k: bytearray(v) for k, v in pickle.load(f).items()}
    for addr, value in changes:
        saved["lin"][addr - LINEAR] = value
    regions = system.SYSTEM.regions
    pieces = [(regions["data"][0], bytes(saved["data"])),
              (regions["heap"][0], bytes(saved["heap"])), (LINEAR, bytes(saved["lin"]))]
    return LiveMemory(systems.RomFile(pieces + system.SYSTEM.rom().pieces).read)


@unittest.skipUnless(HAVE_GAME and os.path.isdir(STATES), "needs the game and the recordings")
class CopyTests(unittest.TestCase):
    def said(self, mem, polls=20):
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        for _ in range(polls):
            step(self.screens, mem, ctx)
        self.assertEqual(ctx.errors_reported, set())
        return said

    def setUp(self):
        self.screens = [Everything()]

    def test_game_select(self):
        said = self.said(copy("game select karate man.pickle"))
        self.assertEqual(len(said), 1)      # everything once, together
        for words in ("Fillbots", "Honeybee Land", "High Score: ---"):
            self.assertIn(words, said[0])
        self.assertNotIn("Café", said[0])   # loaded but hidden

    def test_title_without_the_waiting_pause_menu(self):
        # the list copy, with the title switched on and the file menu off
        mem = copy("list start.pickle", [(0x3119A238, 1), (0x3119A2B8, 0)])
        said = self.said(mem)
        self.assertEqual(len(said), 1)
        self.assertTrue(said[0].startswith("Press A!"))
        self.assertNotIn("Pause", said[0])
        self.assertNotIn("Select save data", said[0])


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class SpeakableTests(unittest.TestCase):
    def test_codes_glyphs_and_lines(self):
        units = [ord(c) for c in "Hold"] + [0x0E, 0, 3, 4, 0x4924, 0xFFB3, 0x20, 0xE000]
        units += [0x0A] + [ord(c) for c in "now"] + [0x0F, 1, 2, ord("!")]
        self.assertEqual(panes.speakable(units), "Hold A now!")


if __name__ == "__main__":
    unittest.main()
