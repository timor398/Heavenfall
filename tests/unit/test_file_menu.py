"""The file menu on a real memory copy (recordings, not in git): the words of
every slot and button, and going in, out and back. Skipped without it."""

import os
import pickle
import sys
import types
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

STATE_FILE = os.path.join(paths.RECORDINGS, "2026-11-24 states", "list start.pickle")
READY = os.path.exists(STATE_FILE) and paths.have_game()
if READY:
    import system
    from verticalblank import systems
    from verticalblank.context import Context
    from verticalblank.memory import LiveMemory
    from verticalblank.step import step
    from screens.file_menu import BUTTON, SLOT, STATE, FileMenu

SCENE = 0x892AB00   # in that copy


@unittest.skipUnless(READY, "needs the recording and the game file")
class FileMenuTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(STATE_FILE, "rb") as f:
            saved = pickle.load(f)
        starts = {"data": system.SYSTEM.regions["data"][0],
                  "heap": system.SYSTEM.regions["heap"][0], "lin": 0x30000000}
        cls.pieces = [(starts[k], v) for k, v in saved.items()] + system.SYSTEM.rom().pieces

    def memory(self, state, slot=0, button=0):
        rom = systems.RomFile(self.pieces)
        changed = {SCENE + STATE: bytes([state]), SCENE + SLOT: slot.to_bytes(4, "little"),
                   SCENE + BUTTON: button.to_bytes(4, "little")}

        def read(addr, n):
            return changed[addr][:n] if addr in changed else rom.read(addr, n)
        return LiveMemory(read)

    def play(self, *memories):
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        screens = [FileMenu()]
        for mem in memories:
            for _ in range(3):
                step(screens, mem, ctx)
        self.assertEqual(ctx.errors, {})
        return said

    def test_slots(self):
        self.assertEqual(self.play(*[self.memory(4, slot=i) for i in range(4)]),
                         ["Select save data!, 1, Citra, Flow 0", "2, Flow 0", "3, Flow 0",
                          "4, Citra, Flow 0"])

    def test_list(self):
        self.assertEqual(self.play(*[self.memory(6, button=i) for i in range(3)]),
                         ["Start", "Change Mii", "Delete"])

    def test_in_out_and_back(self):
        slot = "1, Citra, Flow 0"
        self.assertEqual(self.play(*[self.memory(s) for s in (0, 2, 4, 5, 6, 3, 4, 1, 0, 2, 4)]),
                         ["Select save data!, " + slot, "Start", slot,
                          "Select save data!, " + slot])


if __name__ == "__main__":
    unittest.main()
