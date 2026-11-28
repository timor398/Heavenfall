"""The skip (screens/skip.py) on made-up memory, with the real talk lines
from the game file (skipped without it): where Start/Select jumps to in a
talk, the drum lesson's end, and when it does nothing."""

import os
import sys
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    import system
    from game import sound, talk, tickflow
    from game.language import LANGUAGE
    from retroaccess.memory import Memory
    from screens.skip import MENU, Skip

BOX_AT, INPUT_AT, HELD_AT, RUNNER_AT = 0x08100000, 0x08200000, 0x08300000, 0x08400000


class Ctx:
    def __init__(self):
        self.lines, self.writes = [], []

    def log(self, words):
        self.lines.append(words)

    def write(self, addr, data, why):
        self.writes.append((addr, bytes(data), why))


def memory(label, lines, shown, step=talk.LINE_SHOWN if HAVE_GAME else 3, held=0, runner=None):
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
    blocks = [(0x54D000, bytes(data)), (BOX_AT, bytes(box)), (INPUT_AT, bytes(inp)),
              (HELD_AT, bytes(buttons))]
    if runner is not None:
        blocks.append((RUNNER_AT, bytes(runner)))
    return Memory(blocks)


def runner(now=(0x4CC284, 3), back=((0x406ED0, 2), (0x406F50, 0x2C))):
    """A script runner as seen live in the drum lesson: now in a helper that
    waits for the text, going back into the lesson, then the first-time script."""
    r = bytearray(0x100)
    r[0:4] = tickflow.KINDS[0].to_bytes(4, "little")
    r[tickflow.NOW_START:tickflow.NOW_START + 4] = now[0].to_bytes(4, "little")
    r[tickflow.NOW_AT:tickflow.NOW_AT + 4] = now[1].to_bytes(4, "little")
    for n, (start, at) in enumerate(back):
        o = tickflow.BACK + 8 * n
        r[o:o + 8] = start.to_bytes(4, "little") + at.to_bytes(4, "little")
    return r


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class SkipTest(unittest.TestCase):

    def setUp(self):
        self.now, self.runners, self.playing = LANGUAGE.now, tickflow.runners, sound.playing
        LANGUAGE.now = lambda mem: "EN"
        tickflow.runners = self.fake_runners
        self.songs = {}     # sound number -> objects playing it (the real search reads the heap)
        sound.playing = lambda mem, number: self.songs.get(number, [])

    def tearDown(self):
        LANGUAGE.now, tickflow.runners, sound.playing = self.now, self.runners, self.playing

    @staticmethod
    def fake_runners(mem):
        """The made-up runner, if this memory has one (the real search reads the heap)."""
        try:
            return [RUNNER_AT] if mem.u32(RUNNER_AT) in tickflow.KINDS else []
        except KeyError:
            return []

    def press(self, *args, **kw):
        """Start/Select let go, then pressed: what was written."""
        skip, ctx = Skip(), Ctx()
        skip.watch(memory(*args, held=0, **kw), ctx)
        skip.watch(memory(*args, held=MENU, **kw), ctx)
        return ctx.writes

    def target(self, writes):
        """The line a skip stops at (one write: the count of lines shown)."""
        self.assertEqual(len(writes), 1)
        self.assertEqual(writes[0][0], BOX_AT + talk.SHOWN)
        return int.from_bytes(writes[0][1], "little")

    def ended(self, writes, lines):
        """Every line shown, then A just let go: the game ends the talk."""
        self.assertEqual([(a, d) for a, d, _why in writes],
                         [(BOX_AT + talk.SHOWN, lines.to_bytes(4, "little")),
                          (BOX_AT + talk.STEP, bytes([talk.A_HELD]))])
        self.assertIn("end", writes[0][2])

    def test_ends_the_talk(self):
        # 42 lines, no command that acts (voices only): line 1 is on screen
        self.ended(self.press("map_stage_gr05_intro", 42, 2), 42)
        self.ended(self.press("map_stage_gr05_intro", 42, 41), 42)   # one line left
        self.ended(self.press("map_stage_gr05_intro", 42, 42), 42)   # the last on screen
        self.ended(self.press("map_stage_gr05_intro", 42, 2, step=talk.A_HELD), 42)
        self.ended(self.press("map_gr_opening", 41, 2), 41)        # the opening too

    def test_stops_where_a_command_acts(self):
        # the Gatekeepers: line 20 goes on with another talk
        self.assertEqual(self.target(self.press("map_gate_00_intro", 21, 3)), 20)
        # the talk's music (line 3, Boondog's entrance) doesn't stop it
        self.ended(self.press("map_stage_gr00_intro", 20, 1), 20)

    def test_nothing_to_skip(self):
        self.assertEqual(self.press("map_gate_00_intro", 21, 20), [])    # the acting line is next
        self.assertEqual(self.press("no_such_talk", 10, 2), [])          # not in the game file
        self.assertEqual(self.press("map_stage_gr05_intro", 42, 2, step=2), [])  # no line on screen

    def test_not_in_a_cutscene(self):
        # the Lush ending's good-bye: its script shows the lines; skipping crashed
        self.assertEqual(self.press("map_demo_LED", 11, 1), [])

    def test_ends_the_ending(self):
        # Lush Tower's ending, in its talk: on to the fade (word A4), box untouched
        lush = runner(now=(0x406020, 0x20), back=())
        writes = self.press("map_demo_LED", 11, 1, runner=lush)
        self.assertEqual([(a, d) for a, d, _why in writes],
                         [(RUNNER_AT + tickflow.NOW_AT, (0xA4).to_bytes(4, "little"))])
        # its song playing: faded to silence through its volume slide
        self.songs = {0x10011C1: [0x08500000]}
        writes = self.press("map_demo_LED", 11, 1, runner=lush)
        self.assertEqual([(a, d) for a, d, _why in writes[1:]],
                         [(0x08500000 + sound.TARGET, bytes(4)),
                          (0x08500000 + sound.FRAMES, (30).to_bytes(4, "little")),
                          (0x08500000 + sound.GONE, bytes(4))])
        self.songs = {}
        # in the credits (no talk line): the same; at the fade already: nothing
        self.assertEqual(len(self.press("map_demo_LED", 11, 0, step=0,
                                        runner=runner(now=(0x406020, 0x80), back=()))), 1)
        self.assertEqual(self.press("map_demo_LED", 11, 0, step=0,
                                    runner=runner(now=(0x406020, 0xA4), back=())), [])

    def test_ends_the_lesson(self):
        # no talk line (step 0), the lesson in the runner's places to go back to
        end = ((tickflow.LESSON_RETURN - tickflow.LESSON) // 4).to_bytes(4, "little")
        writes = self.press("map_gr_opening", 41, 0, step=0, runner=runner())
        self.assertEqual([(a, d) for a, d, _why in writes],
                         [(RUNNER_AT + tickflow.BACK + 8 + 4, end)])
        # the lesson running itself (between two texts): its position now
        writes = self.press("map_gr_opening", 41, 0, step=0,
                            runner=runner(now=(0x406F50, 0x100), back=((0x406ED0, 2),)))
        self.assertEqual([(a, d) for a, d, _why in writes], [(RUNNER_AT + tickflow.NOW_AT, end)])

    def test_no_lesson(self):
        self.assertEqual(self.press("map_gr_opening", 41, 0, step=0), [])     # no runner
        other = runner(back=((0x406ED0, 2), (0x123456, 4)))
        self.assertEqual(self.press("map_gr_opening", 41, 0, step=0, runner=other), [])
        done = runner(back=((0x406ED0, 2), (0x406F50, 0x464)))           # already at its end
        self.assertEqual(self.press("map_gr_opening", 41, 0, step=0, runner=done), [])

    def test_only_on_a_new_press(self):
        skip, ctx = Skip(), Ctx()
        for held in (0, MENU, MENU, MENU):     # held down: one skip
            skip.watch(memory("map_stage_gr05_intro", 42, 2, held=held), ctx)
        self.assertEqual(ctx.writes, self.press("map_stage_gr05_intro", 42, 2))   # one skip
        skip = Skip()
        skip.watch(memory("map_stage_gr05_intro", 42, 2, held=MENU), Ctx())
        self.assertEqual(skip.held, True)       # held at the start: not a press


if __name__ == "__main__":
    unittest.main()
