"""The skip (screens/skip.py) on made-up memory, with the real talk lines
from the game file (skipped without it): where Start/Select jumps to in a
talk, the drum lesson's end, how an ending's song stops, and when it does
nothing."""

import os
import struct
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
    from verticalblank.memory import Memory
    from screens.skip import MENU, SONG_FADE, Skip

BOX_AT, INPUT_AT, HELD_AT, RUNNER_AT, MANAGER_AT = 0x08100000, 0x08200000, 0x08300000, 0x08400000, 0x08500000
PLAYER_AT, MUSIC_AT, SOUND_AT, SONG_AT = 0x08600000, 0x08700000, 0x08800000, 0x08900000
DATA = 0x54C000
if HAVE_GAME:       # the scripts that can be skipped, in the order of mod/versions
    LUSH, CREDITS, PICTURE, RECORDS = tickflow.ENDINGS
    RECORDS_KIND, PICTURE_KIND = tickflow.KINDS[2:4]


class Ctx:
    def __init__(self):
        self.lines, self.writes = [], []

    def log(self, words):
        self.lines.append(words)

    def write(self, addr, data, why):
        self.writes.append((addr, bytes(data), why))


def memory(label, lines, shown, step=talk.LINE_SHOWN if HAVE_GAME else 3, held=0, runner=None, playing=(None, None)):
    """playing: the last sound's volume slide and the music's (from, to, frames,
    frames gone), None for silence."""
    box = bytearray(0x200)
    box[talk.STEP] = step
    box[talk.LABEL:talk.LABEL + len(label)] = label.encode()
    box[talk.LINES:talk.LINES + 4] = lines.to_bytes(4, "little")
    box[talk.SHOWN:talk.SHOWN + 4] = shown.to_bytes(4, "little")
    data = bytearray(0x4000)
    for addr, value in ((talk.BOX, BOX_AT), (system.VERSION.BUTTONS, INPUT_AT), (tickflow.MANAGER, MANAGER_AT),
                        (system.VERSION.SOUND_PLAYER, PLAYER_AT)):
        data[addr - DATA:addr - DATA + 4] = value.to_bytes(4, "little")
    inp = bytearray(16)
    inp[4:8] = HELD_AT.to_bytes(4, "little")
    buttons = bytearray(16)
    buttons[4:8] = held.to_bytes(4, "little")
    manager = bytearray(0x110)     # the game's list of runners: this one, or none
    manager[tickflow.RUNNING:tickflow.RUNNING + 4] = (RUNNER_AT if runner else 0).to_bytes(4, "little")
    manager[sound.MUSIC:sound.MUSIC + 4] = MUSIC_AT.to_bytes(4, "little")
    player, music = bytearray(0x100), bytearray(8)
    for handle, at, slide in ((memoryview(player)[sound.LAST:], SOUND_AT, playing[0]), (memoryview(music), SONG_AT, playing[1])):
        handle[sound.PLAYING:sound.PLAYING + 4] = (at if slide else 0).to_bytes(4, "little")
    blocks = [(PLAYER_AT, bytes(player)), (MUSIC_AT, bytes(music)), (DATA, bytes(data)), (MANAGER_AT, bytes(manager)), (BOX_AT, bytes(box)), (INPUT_AT, bytes(inp)),
              (HELD_AT, bytes(buttons))]
    for at, slide in ((SOUND_AT, playing[0]), (SONG_AT, playing[1])):
        if slide:
            blocks.append((at, bytes(sound.SLIDE) + struct.pack("<2f2I", *slide)))
    if runner is not None:
        blocks.append((RUNNER_AT, bytes(runner)))
    return Memory(blocks)


def runner(now=(0x4CC284, 3), back=((0x406ED0, 2), (tickflow.LESSON if HAVE_GAME else 0, 0x2C))):
    """A script runner as in the drum lesson: now in a helper that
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
        self.now = LANGUAGE.now
        LANGUAGE.now = lambda mem: "EN"

    def tearDown(self):
        LANGUAGE.now = self.now

    def press(self, *args, **kw):
        """Start/Select let go, then pressed: what was written."""
        skip, ctx = Skip(), Ctx()
        skip.watch(memory(*args, held=0, **kw), ctx)
        skip.watch(memory(*args, held=MENU, **kw), ctx)
        return ctx.writes

    def target(self, writes):
        """The line a skip goes to: the count of lines shown, then A just let go."""
        self.assertEqual([a for a, _d, _why in writes], [BOX_AT + talk.SHOWN, BOX_AT + talk.STEP])
        self.assertEqual(writes[1][1], bytes([talk.A_HELD]))
        self.assertNotIn("end", writes[0][2])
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

    def test_goes_to_where_a_command_acts(self):
        # the Gatekeepers: line 20 goes on with another talk
        self.assertEqual(self.target(self.press("map_gate_00_intro", 21, 3)), 20)
        self.assertEqual(self.target(self.press("map_gate_00_intro", 21, 20)), 20)    # it is next
        # the talk's music (line 3, Boondog's entrance) doesn't stop it
        self.ended(self.press("map_stage_gr00_intro", 20, 1), 20)

        # Tibby and his mother: the Palace waking up (line 33) is only a look
        self.ended(self.press("map_stage_skTED_endA", 64, 1), 64)

    def test_nothing_to_skip(self):
        self.assertEqual(self.press("no_such_talk", 10, 2), [])          # not in the game file
        self.assertEqual(self.press("map_stage_gr05_intro", 42, 2, step=2), [])  # no line on screen

    def test_not_in_a_cutscene(self):
        # the Lush ending's good-bye: its script shows the lines; skipping crashed
        self.assertEqual(self.press("map_demo_LED", 11, 1), [])

    def test_ends_the_ending(self):
        # Lush Tower's ending, in its talk: on to the fade (word A1), box untouched
        lush = runner(now=(LUSH, 0x20), back=())
        writes = self.press("map_demo_LED", 11, 1, runner=lush)
        self.assertEqual([(a, d) for a, d, _why in writes],
                         [(RUNNER_AT + tickflow.NOW_AT, (0xA1).to_bytes(4, "little"))])
        # in the credits (no talk line): the same; at the fade already: nothing
        self.assertEqual(len(self.press("map_demo_LED", 11, 0, step=0,
                                        runner=runner(now=(LUSH, 0x80), back=()))), 1)
        self.assertEqual(self.press("map_demo_LED", 11, 0, step=0,
                                    runner=runner(now=(LUSH, 0xA1), back=())), [])

    def test_ends_the_staff_credits(self):
        # after Songbird Tower: on to the script's return, not past it into the next script
        credits = runner(now=(CREDITS, 0x20), back=((0x4067A4, 2),))
        writes = self.press("map_demo_LED", 11, 0, step=0, runner=credits)
        self.assertEqual([(a, d) for a, d, _why in writes],
                         [(RUNNER_AT + tickflow.NOW_AT, ((tickflow.ENDINGS[CREDITS][0] - CREDITS) // 4).to_bytes(4, "little"))])

    def test_ends_the_game_records(self):
        # how often each game was played, after the last ending: on to its fade
        records = runner(now=(RECORDS, 0x2A), back=((0x406CB0, 2),))
        records[0:4] = RECORDS_KIND.to_bytes(4, "little")
        writes = self.press("map_demo_LED", 11, 0, step=0, runner=records)
        self.assertEqual([(a, d) for a, d, _why in writes],
                         [(RUNNER_AT + tickflow.NOW_AT, (0x38).to_bytes(4, "little"))])

    def test_ends_the_last_picture(self):
        # Heaven World got its prince back: from the wait for the picture to the
        # narrator's goodbye, from that to the fade, and at the fade nothing
        for now, to in ((0x11, 0x13), (0x13, 0x28), (0x24, 0x28), (0x28, None)):
            picture = runner(now=(PICTURE, now), back=((0x40AAD4, 2), (0x40AAF0, 0x3A)))
            picture[0:4] = PICTURE_KIND.to_bytes(4, "little")
            writes = self.press("map_stage_skTED_endA", 64, 64, step=0, runner=picture)
            self.assertEqual([(a, d) for a, d, _why in writes],
                             [] if to is None else [(RUNNER_AT + tickflow.NOW_AT, to.to_bytes(4, "little"))])

    def test_stops_the_song_of_an_ending(self):
        def stopped(at, volume):
            """The fade from this volume, the frames left, and only then the stop itself."""
            return [(at + sound.SLIDE, struct.pack("<2f2I", volume, 0, SONG_FADE, 0)),
                    (at + sound.FRAMES_LEFT, SONG_FADE.to_bytes(4, "little")), (at + sound.ENDS, b"\x01")]

        def writes(*playing):
            lush = runner(now=(LUSH, 0x80), back=())
            return [(a, d) for a, d, _why in self.press("map_demo_LED", 11, 0, step=0, runner=lush, playing=playing)][1:]

        self.assertEqual(writes((1, 1, 0, 0), None), stopped(SOUND_AT, 1))
        # the song in the middle of a slide of its own, from 1 to 0.5: from there
        self.assertEqual(writes(None, (1, 0.5, 60, 30)), stopped(SONG_AT, 0.75))
        self.assertEqual(writes((1, 1, 0, 0), (1, 1, 0, 0)), stopped(SOUND_AT, 1) + stopped(SONG_AT, 1))

    def test_ends_the_lesson(self):
        # no talk line (step 0), the lesson in the runner's places to go back to
        end = ((tickflow.LESSON_RETURN - tickflow.LESSON) // 4).to_bytes(4, "little")
        writes = self.press("map_gr_opening", 41, 0, step=0, runner=runner())
        self.assertEqual([(a, d) for a, d, _why in writes],
                         [(RUNNER_AT + tickflow.BACK + 8 + 4, end)])
        # the lesson running itself (between two texts): its position now
        writes = self.press("map_gr_opening", 41, 0, step=0,
                            runner=runner(now=(tickflow.LESSON, 0x100), back=((0x406ED0, 2),)))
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
