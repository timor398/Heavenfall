"""The file menu on made-up memory: the words of every slot and button, and
going in, out and back."""

import os
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from made_up import HAVE_GAME, SCENE, Memory, box  # noqa: E402

if HAVE_GAME:
    import system
    from settings import MENU, POSITIONS
    from verticalblank.context import Context
    from verticalblank.step import step
    from screens.file_menu import BUTTON, SCREEN, SLOT, STATE, FileMenu


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class FileMenuTests(unittest.TestCase):
    def memory(self, state, slot=0, button=0, message=None):
        """Four slots, of which the first and the last are in use. message: in a
        box over them."""
        memory = Memory(system.VERSION.TITLE_SCENE)
        boxes = [box("T_file_top", "Select save data!")]
        for n, name in enumerate(("Ann", "", "", "Bob")):
            boxes += [box("T_name_%02d" % n, name), box("T_nori_t_%02d" % n, "Flow"), box("T_nori_%02d" % n, str(n))]
        boxes += [box("T_button_%02d" % n, name) for n, name in enumerate(("Start", "Change Mii", "Delete"))]
        over = [(1, [box("T_system_cmn", message)])] if message else []
        screen = memory.screens((1, boxes), *over)[0]
        memory.put((SCENE + STATE, state), size=1)
        memory.put((SCENE + SLOT, slot), (SCENE + BUTTON, button), (SCENE + SCREEN, screen))
        return memory.now()

    def play(self, *memories):
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        ctx.menu = MENU
        screens = [FileMenu()]
        for mem in memories:
            for _ in range(3):
                step(screens, mem, ctx)
        self.assertEqual(ctx.errors, {})
        return said

    def test_slots(self):
        self.assertEqual(self.play(*[self.memory(4, slot=i) for i in range(4)]),
                         ["Select save data!, 1 of 4, Ann, Flow 0", "2 of 4, Flow 1", "3 of 4, Flow 2", "4 of 4, Bob, Flow 3"])

    def test_without_positions_a_slot_keeps_its_number(self):
        with mock.patch.object(POSITIONS, "value", False):
            self.assertEqual(self.play(self.memory(4, slot=1), self.memory(6, button=1)),
                             ["Select save data!, 2, Flow 1", "Change Mii"])

    def test_list(self):
        self.assertEqual(self.play(*[self.memory(6, button=i) for i in range(3)]),
                         ["Start, 1 of 3", "Change Mii, 2 of 3", "Delete, 3 of 3"])

    def test_in_out_and_back(self):
        slot = "1 of 4, Ann, Flow 0"
        self.assertEqual(self.play(*[self.memory(s) for s in (0, 2, 4, 5, 6, 3, 4, 1, 0, 2, 4)]),
                         ["Select save data!, " + slot, "Start, 1 of 3", slot,
                          "Select save data!, " + slot])

    def test_deleting_says_how_and_when_it_is_done(self):
        how, done = "To delete, hold X and Y.", "Save data has been deleted."
        self.assertEqual(self.play(self.memory(6, button=2), self.memory(11), self.memory(12, message=how),
                                   self.memory(13, message=how), self.memory(13), self.memory(13, message=done),
                                   self.memory(3), self.memory(4)),
                         ["Delete, 3 of 3", how, done, "Select save data!, 1 of 4, Ann, Flow 0"])

    def test_the_way_back_from_deleting(self):
        how = "To delete, hold X and Y."
        delete = "Delete, 3 of 3"
        self.assertEqual(self.play(self.memory(12, message=how), self.memory(6, button=2), self.memory(12, message=how)),
                         [how, delete, how])


if __name__ == "__main__":
    unittest.main()
