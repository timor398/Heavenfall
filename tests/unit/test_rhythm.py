"""Practice or real game (game/rhythm.py) and the Challenge Train's page
(game/challenge.py), on a small made-up memory laid out as the code says."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    import system
    from game import challenge, rhythm
    from retroaccess import systems
    from retroaccess.memory import LiveMemory

DATA, HOLDER, SCENE, SCRIPTS = 0x54E000, 0x8000000, 0x8001000, 0x8002000


def memory(kind=0, number=0, skip=0, step=2, back=0, stop=0, scripts=SCRIPTS):
    v = system.VERSION
    data, heap = bytearray(0x2000), bytearray(0x4000)

    def put(area, start, addr, value, size=4):
        area[addr - start:addr - start + size] = value.to_bytes(size, "little")
    put(data, DATA, v.CURRENT_SCENE, HOLDER)
    put(data, DATA, v.SCRIPT_MANAGER, scripts)
    put(heap, HOLDER, HOLDER + 4, SCENE)
    put(heap, HOLDER, SCENE, kind)
    put(heap, HOLDER, SCENE + 0x98, number)
    put(heap, HOLDER, SCENE + challenge.STEP, step)
    put(heap, HOLDER, SCENE + challenge.BACK, back, 1)
    put(heap, HOLDER, SCENE + challenge.STOP, stop, 1)
    put(heap, HOLDER, SCRIPTS + rhythm.SKIP, skip, 1)
    return LiveMemory(systems.RomFile([(DATA, bytes(data)), (HOLDER, bytes(heap))]).read)


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class Rhythm(unittest.TestCase):
    def test_playing(self):
        self.assertTrue(rhythm.playing(memory(number=0x14)))            # Frog Hop
        self.assertFalse(rhythm.playing(memory(number=0x14, skip=1)))   # its practice
        self.assertFalse(rhythm.playing(memory(number=0x47)))           # the game list
        self.assertFalse(rhythm.playing(memory(number=0x14, scripts=0)))    # can't be told

    def test_the_trains_page(self):
        train = system.VERSION.CHALLENGE_TRAIN_SCENE
        self.assertFalse(challenge.page_is_old(memory(kind=train)))     # in the player's hands
        for old in ({"step": 8}, {"step": 5}, {"back": 1}, {"stop": 0xFF}):
            self.assertTrue(challenge.page_is_old(memory(kind=train, **old)), old)
        self.assertFalse(challenge.page_is_old(memory(step=8)))         # another scene


if __name__ == "__main__":
    unittest.main()
