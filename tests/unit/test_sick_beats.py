"""The Sick Beats cue (cues/sick_beats.py) on made-up memory: the game's laugh
is turned to the place of the virus that laughs next, before it laughs, and
each laugh is logged, with a line if it was turned to the wrong place."""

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
    from cues.sick_beats import SickBeats
    from settings import SICK_BEATS
    from game import sick_beats, sound, tickflow
    from verticalblank.memory import Memory

HOLDER, SCENE_AT, VIRUS_AT, PICTURE_AT = 0x08100000, 0x08200000, 0x08300000, 0x08400000
PLAYER, FILES, FILE = 0x08500000, 0x08600000, 0x31600000
SCRIPT, MANAGER, RUNNER = 0x003BE000, 0x08700000, 0x08800000
LAUGH, HIT = 3, 14


class Ctx:
    def __init__(self):
        self.lines, self.writes = [], []

    def log(self, words):
        self.lines.append(words)

    def write(self, addr, data, why):
        self.writes.append((addr, data))


def u32(n):
    return n.to_bytes(4, "little")


def scripts(waits):
    """[(address, bytes)] of the script manager with a runner for each of
    waits: (virus, ticks it waits, does it laugh after that)."""
    # an instruction with an argument, then the laugh with its own, then a wait
    laughing = u32(0x410) + u32(1) + u32(0x400 | sick_beats.LAUGH_STEP) + u32(0x30) + u32(0xC000E)
    hiding = u32(0x410) + u32(1) + u32(0xC000E) + u32(0x400 | sick_beats.LAUGH_STEP) + u32(0x30)
    last, blocks = 0, [(SCRIPT, laughing + hiding)]
    for i, (virus, ticks, laughs) in enumerate(waits):
        runner = bytearray(0x110)
        runner[0:4] = u32(system.VERSION.VIRUS_SCRIPT)
        runner[tickflow.NOW_START:tickflow.NOW_START + 4] = u32(SCRIPT)
        runner[tickflow.NOW_AT:tickflow.NOW_AT + 4] = u32(0 if laughs else len(laughing) // 4)
        runner[tickflow.WAIT:tickflow.WAIT + 4] = struct.pack("<f", ticks)
        runner[sick_beats.VIRUS_NUMBER] = virus
        runner[tickflow.BEFORE:tickflow.BEFORE + 4] = u32(last)
        last = RUNNER + 0x1000 * i
        blocks.append((last, bytes(runner)))
    return blocks + [(tickflow.MANAGER, u32(MANAGER)), (MANAGER + tickflow.RUNNING, u32(last))]


def memory(viruses, kind=None, waits=(), score=None, count=-1):
    """The current scene (Sick Beats unless kind) with viruses: (place,
    animation) each, None for one not in use. waits: their scripts. score:
    the laugh in the sound file, the game's own unless given. count: the
    laughs so far, as the score counts them."""
    laugh = [(FILE + system.VERSION.LAUGH_SCORE, (score or sick_beats.ORIGINAL).ljust(72, b"\0")),
             (sick_beats.COUNTER, (count & 0xFFFF).to_bytes(2, "little"))]
    holder = bytearray(8)
    holder[4:8] = SCENE_AT.to_bytes(4, "little")
    scene = bytearray(0x100)
    scene[0:4] = (kind or sick_beats.KIND).to_bytes(4, "little")
    virus_bytes = bytearray(0x20 * sick_beats.COUNT)
    pictures = bytearray(0x20 * sick_beats.COUNT)
    for i in range(sick_beats.COUNT):
        at, v = 0x20 * i, viruses[i] if i < len(viruses) else None
        scene[sick_beats.VIRUSES + 4 * i:sick_beats.VIRUSES + 4 * i + 4] = (VIRUS_AT + at).to_bytes(4, "little")
        virus_bytes[at + sick_beats.PICTURE:at + sick_beats.PICTURE + 4] = (PICTURE_AT + at).to_bytes(4, "little")
        colour = 0xFFFFFFC4 if v is None else 0
        virus_bytes[at + sick_beats.COLOUR:at + sick_beats.COLOUR + 4] = colour.to_bytes(4, "little")
        if v is not None:
            virus_bytes[at + sick_beats.PLACE] = v[0]
            pictures[at + sick_beats.ANIMATION:at + sick_beats.ANIMATION + 2] = v[1].to_bytes(2, "little")
    return Memory([(system.VERSION.CURRENT_SCENE, HOLDER.to_bytes(4, "little")),
                   (HOLDER, bytes(holder)), (SCENE_AT, bytes(scene)),
                   (VIRUS_AT, bytes(virus_bytes)), (PICTURE_AT, bytes(pictures)),
                   (system.VERSION.SOUND_PLAYER, u32(PLAYER)), (PLAYER + sound.FILES, u32(FILES)),
                   (FILES + 4 + 4 * system.VERSION.LAUGH_FILE, u32(FILE))] + laugh + scripts(waits))


@unittest.skipUnless(HAVE_GAME, "needs the game file (the version)")
class SickBeatsTests(unittest.TestCase):
    def turned(self, viruses, waits, score=None, count=-1):
        """The turns the next laughs take, in order, once the cue has written:
        as many as there are waits. count: the laughs so far. Empty when it
        writes nothing."""
        mem = memory(viruses, waits=waits, score=score, count=count)
        ctx = self.play(mem, mem)       # it is written on the second look
        if not ctx.writes:
            return []
        data = bytearray((score or sick_beats.ORIGINAL).ljust(72, b"\0"))
        for addr, new in ctx.writes:
            at = addr - FILE - system.VERSION.LAUGH_SCORE
            data[at:at + len(new)] = new
        turns = sick_beats.turns_in(bytes(data[:len(sick_beats.score([sick_beats.MIDDLE] * 4))]))
        return [turns[(count + 1 + i) % 4] for i in range(len(waits))]

    def test_the_laugh_is_turned_before_it_starts(self):
        for place, turn in ((1, (127, 0)), (2, (64, 7)), (3, (0, 0)), (4, (64, -7))):
            self.assertEqual(self.turned([(place, 0)], [(0, 40.0, True)]), [turn])

    def test_the_virus_that_laughs_next(self):
        right, left, middle = (127, 0), (0, 0), sick_beats.MIDDLE
        self.assertEqual(self.turned([(3, 0), (1, 0)], [(0, 90.0, True), (1, 20.0, True)]), [right, left])
        self.assertEqual(self.turned([(3, 0), (1, 0)], [(0, 5.0, False), (1, 20.0, True)]), [right, middle])  # no laugh after its wait
        self.assertEqual(self.turned([None, (1, 0)], [(0, 5.0, True), (1, 20.0, True)]), [right, middle])     # the first is gone
        self.assertEqual(self.turned([(1, 0)], []), [])                         # no script
        self.assertEqual(self.turned([(6, 0)], [(0, 5.0, True)]), [])           # no place to hit it

    def test_viruses_that_laugh_together(self):
        four = [(2, 0), (1, 0), (4, 0), (3, 0)]
        waits = [(virus, 20.0, True) for virus in range(4)]
        for count in range(-1, 4):      # whichever turn is next
            self.assertEqual(self.turned(four[:2], waits[:2], count=count), [(127, 0), (64, 7)])
            self.assertEqual(self.turned(four, waits, count=count), [(127, 0), (64, 7), (0, 0), (64, -7)])

    def test_a_laugh_that_just_starts_is_left_alone(self):
        viruses = [(4, 0), (1, 0)]
        waits = [(0, 1.0, True), (1, 25.0, True)]       # down laughs next, then right
        after = [(0, 48.0, False), (1, 24.0, True)]     # the script of down went on
        score = sick_beats.score([(64, -7), (127, 0), (64, 0), (64, 0)])
        before = memory(viruses, waits=waits, score=score)
        not_read_yet = memory(viruses, waits=after, score=score)
        read = memory(viruses, waits=after, score=score, count=0)
        self.assertEqual(self.play(before, before, not_read_yet, read, read).writes, [])

    def test_nothing_is_written_over_another_score(self):
        self.assertEqual(self.turned([(1, 0)], [(0, 40.0, True)], score=bytes(72)), [])

    def test_a_turned_laugh_is_turned_again(self):
        up = sick_beats.score([(64, 7)] * 4)
        self.assertEqual(self.turned([(3, 0)], [(0, 40.0, True)], score=up, count=2), [(0, 0)])

    def test_off(self):
        """The game's own laugh is left alone, a turned one goes back."""
        self.addCleanup(setattr, SICK_BEATS, "value", True)
        SICK_BEATS.value = False
        viruses, waits = [(1, 0)], [(0, 40.0, True)]
        self.assertEqual(self.turned(viruses, waits), [])
        self.assertEqual(self.turned(viruses, waits, score=sick_beats.score([(64, 7)] * 4)), [sick_beats.MIDDLE])
        self.assertEqual(self.turned(viruses, waits, score=sick_beats.score([sick_beats.MIDDLE] * 4)), [])
        self.assertEqual(self.turned(viruses, waits, score=bytes(72)), [])

    def play(self, *memories):
        cue, ctx = SickBeats(), Ctx()
        for mem in memories:
            cue.watch(mem, ctx)
        return ctx

    def test_each_laugh(self):
        ctx = self.play(memory([(1, 0)]), memory([(1, LAUGH)]), memory([(2, HIT)]),
                        memory([(2, LAUGH)]), memory([(3, HIT)]), memory([(3, LAUGH)]),
                        memory([(4, HIT)]), memory([(4, LAUGH)]), memory([(4, LAUGH)]))
        self.assertEqual([line for line in ctx.lines if line.startswith("virus:")],
                         ["virus: right", "virus: up", "virus: left", "virus: down"])

    def test_a_laugh_from_the_wrong_side_is_logged(self):
        wait = [(0, 40.0, True)]
        first = memory([(1, 0)], waits=wait)
        right = self.play(first, first, memory([(1, LAUGH)], waits=wait))
        self.assertEqual(right.lines, ["virus: right"])
        wrong = self.play(first, first, memory([(2, LAUGH)], waits=wait))
        self.assertEqual(wrong.lines, ["virus: up", "Sick Beats: laughed up, but the laughs were turned right"])

    def test_first_look_and_second_virus(self):
        self.assertEqual(self.play(memory([(1, LAUGH)]), memory([(1, LAUGH)])).lines, [])
        ctx = self.play(memory([(2, LAUGH), None]), memory([(2, LAUGH), (1, 0)]),
                        memory([(2, LAUGH), (1, LAUGH + 2)]))
        self.assertEqual([line for line in ctx.lines if line.startswith("virus:")], ["virus: right"])

    def test_other_scene(self):
        waits = [(0, 40.0, True)]
        other = memory([(1, LAUGH)], kind=system.VERSION.LIST_SCENE, waits=waits)
        ctx = self.play(other, other)
        self.assertEqual((ctx.lines, ctx.writes), ([], []))


if __name__ == "__main__":
    unittest.main()
