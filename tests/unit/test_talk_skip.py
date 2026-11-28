"""The talk skip (screens/talk_skip.py) on made-up memory, with the real talk
lines from the game file (skipped without it): where Select jumps to, and
when it does nothing."""

import os
import sys
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    import system
    from game import talk
    from game.language import LANGUAGE
    from retroaccess.memory import Memory
    from screens.talk_skip import SELECT, TalkSkip

BOX_AT, INPUT_AT, HELD_AT = 0x08100000, 0x08200000, 0x08300000


class Ctx:
    def __init__(self):
        self.lines, self.writes = [], []

    def log(self, words):
        self.lines.append(words)

    def write(self, addr, data, why):
        self.writes.append((addr, bytes(data), why))


def memory(label, lines, shown, step=talk.LINE_SHOWN if HAVE_GAME else 3, held=0):
    box = bytearray(0x200)
    box[talk.STEP] = step
    box[talk.LABEL:talk.LABEL + len(label)] = label.encode()
    box[talk.LINES:talk.LINES + 4] = lines.to_bytes(4, "little")
    box[talk.SHOWN:talk.SHOWN + 4] = shown.to_bytes(4, "little")
    data = bytearray(0x3000)
    for addr, value in ((talk.BOX, BOX_AT), (system.VERSION.BUTTONS, INPUT_AT)):
        data[addr - 0x54D000:addr - 0x54D000 + 4] = value.to_bytes(4, "little")
    inp = bytearray(16)
    inp[4:8] = HELD_AT.to_bytes(4, "little")
    buttons = bytearray(16)
    buttons[4:8] = held.to_bytes(4, "little")
    return Memory([(0x54D000, bytes(data)), (BOX_AT, bytes(box)), (INPUT_AT, bytes(inp)),
                   (HELD_AT, bytes(buttons))])


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class TalkSkipTest(unittest.TestCase):

    def setUp(self):
        self.now = LANGUAGE.now
        LANGUAGE.now = lambda mem: "EN"

    def tearDown(self):
        LANGUAGE.now = self.now

    def press(self, *args, **kw):
        """Select let go, then pressed: what was written."""
        skip, ctx = TalkSkip(), Ctx()
        skip.watch(memory(*args, held=0, **kw), ctx)
        skip.watch(memory(*args, held=SELECT, **kw), ctx)
        return ctx.writes

    def target(self, writes):
        self.assertEqual(len(writes), 1)
        self.assertEqual(writes[0][0], BOX_AT + talk.SHOWN)
        return int.from_bytes(writes[0][1], "little")

    def test_jumps_to_the_last_line(self):
        # 42 lines, no command that acts (typing sounds only): line 1 is on screen
        self.assertEqual(self.target(self.press("map_stage_gr05_intro", 42, 2)), 41)

    def test_stops_where_a_command_acts(self):
        # the Gatekeepers: line 20 goes on with another talk
        self.assertEqual(self.target(self.press("map_gate_00_intro", 21, 3)), 20)
        # music started or stopped on line 3
        self.assertEqual(self.target(self.press("map_stage_gr00_intro", 20, 1)), 3)

    def test_nothing_to_skip(self):
        self.assertEqual(self.press("map_gate_00_intro", 21, 20), [])    # the acting line is next
        self.assertEqual(self.press("map_stage_gr05_intro", 42, 41), [])  # the last line is next
        self.assertEqual(self.press("map_gr_opening", 41, 2), [])        # the opening: never
        self.assertEqual(self.press("no_such_talk", 10, 2), [])          # not in the game file
        self.assertEqual(self.press("map_stage_gr05_intro", 42, 2, step=2), [])  # no line on screen

    def test_only_on_a_new_press(self):
        skip, ctx = TalkSkip(), Ctx()
        for held in (0, SELECT, SELECT, SELECT):     # held down: one skip
            skip.watch(memory("map_stage_gr05_intro", 42, 2, held=held), ctx)
        self.assertEqual(len(ctx.writes), 1)
        skip = TalkSkip()
        skip.watch(memory("map_stage_gr05_intro", 42, 2, held=SELECT), Ctx())
        self.assertEqual(skip.held, True)       # held at the start: not a press


if __name__ == "__main__":
    unittest.main()
