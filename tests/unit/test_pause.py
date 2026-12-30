"""The pause menu: said as the game opens it, before it slides into view, and
not again on its way out. On a made-up menu."""

import os
import sys
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    from game import layers, panes
    from screens import pause
    from verticalblank.memory import Memory

MENU, ANIMATIONS, OPENING = 0x08100000, 0x08200000, 0x08300000


def memory(opened, chosen=0):
    """The menu on its first item of two."""
    def put(size, *values):
        data = bytearray(size)
        for at, value in values:
            data[at:at + 4] = value.to_bytes(4, "little")
        return bytes(data)
    return Memory([
        (pause.POINTER, put(4, (0, MENU))),
        (MENU, put(0x80, (0, pause.KIND), (pause.ANIMATIONS, ANIMATIONS), (layers.ON, 1),
                   (pause.COUNT, 2), (pause.CHOSEN, chosen))),
        (ANIMATIONS, put(4, (0, OPENING))),
        (OPENING, put(0x20, (pause.RUNS, opened)))])


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class PauseTests(unittest.TestCase):
    def setUp(self):
        for module, name, fake in ((panes, "tree", lambda mem, screen: {"T_top_00": 0, "T_pause_00": 1}),
                                   (layers, "shows", lambda mem, pane: True),
                                   (layers, "in_view", lambda mem, pane, display: self.in_view)):
            self.addCleanup(setattr, module, name, getattr(module, name))
            setattr(module, name, fake)

    def test_up_from_the_moment_it_opens(self):
        self.in_view = False
        self.assertTrue(pause.Pause().detect(memory(opened=1)))
        self.assertFalse(pause.Pause().detect(memory(opened=0)))

    def test_still_up_while_it_leaves(self):
        self.in_view = True
        mem = memory(opened=0)
        self.assertTrue(pause.Pause().detect(mem))
        self.assertTrue(pause.closing(mem, MENU))
        self.assertTrue(pause.closing(memory(opened=1, chosen=1), MENU))
        self.assertFalse(pause.closing(memory(opened=1), MENU))


if __name__ == "__main__":
    unittest.main()
