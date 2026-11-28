"""The Sick Beats beep (cues/sick_beats.py) on made-up memory: a beep from
the right side for each dash, none for going in, none on the first look at
the scene, and none outside it."""

import os
import sys
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    import system
    from cues.sick_beats import SickBeats
    from game import sick_beats
    from retroaccess.memory import Memory

HOLDER, SCENE_AT, VIRUS_AT = 0x08100000, 0x08200000, 0x08300000


class Tone:
    def __init__(self):
        self.beeps, self.offs = [], 0

    def schedule(self, changes, label=None):
        self.beeps.append(changes[0][1])

    def off(self):
        self.offs += 1


class Ctx:
    def __init__(self):
        self.tone, self.lines = Tone(), []

    def log(self, words):
        self.lines.append(words)


def memory(steps, kind=None):
    """The current scene (Sick Beats unless kind) with viruses at these
    steps (None: not in use)."""
    data = bytearray(0x10)
    holder = bytearray(8)
    holder[4:8] = SCENE_AT.to_bytes(4, "little")
    scene = bytearray(0x100)
    scene[0:4] = (kind or sick_beats.KIND).to_bytes(4, "little")
    viruses = bytearray(0x20 * sick_beats.COUNT)
    for i in range(sick_beats.COUNT):
        at = VIRUS_AT + 0x20 * i
        scene[sick_beats.VIRUSES + 4 * i:sick_beats.VIRUSES + 4 * i + 4] = at.to_bytes(4, "little")
        step = steps[i] if i < len(steps) else None
        colour = 0xFFFFFFC4 if step is None else 0
        viruses[0x20 * i + sick_beats.COLOUR:0x20 * i + sick_beats.COLOUR + 4] = colour.to_bytes(4, "little")
        viruses[0x20 * i + sick_beats.STEP] = step or 0
    current = system.VERSION.CURRENT_SCENE
    data[0:4] = HOLDER.to_bytes(4, "little")
    return Memory([(current, bytes(data[:4])), (HOLDER, bytes(holder)), (SCENE_AT, bytes(scene)),
                   (VIRUS_AT, bytes(viruses))])


@unittest.skipUnless(HAVE_GAME, "needs the game file (the version)")
class SickBeatsTests(unittest.TestCase):
    def play(self, *memories):
        cue, ctx = SickBeats(), Ctx()
        for mem in memories:
            cue.watch(mem, ctx)
        return ctx

    def test_each_dash(self):
        ctx = self.play(memory([1]), memory([2]), memory([3]), memory([4]), memory([5]),
                        memory([6]))
        self.assertEqual([(b["pan"], b["freq"]) for b in ctx.tone.beeps],
                         [(1.0, 660), (0.0, 990), (-1.0, 660), (0.0, 440)])
        self.assertEqual(ctx.lines, ["Sick Beats: viruses at steps [1, None, None, None, None, None, None, None]",
                                     "virus: right", "virus: up", "virus: left", "virus: down"])

    def test_quiet_on_first_look_and_when_nothing_moves(self):
        ctx = self.play(memory([3, 2]), memory([3, 2]))
        self.assertEqual(ctx.tone.beeps, [])

    def test_second_virus(self):
        ctx = self.play(memory([4, None]), memory([4, 1]), memory([4, 2]))
        self.assertEqual([b["pan"] for b in ctx.tone.beeps], [1.0])

    def test_other_scene(self):
        ctx = self.play(memory([1], kind=0x4F2B20), memory([2], kind=0x4F2B20))
        self.assertEqual(ctx.tone.beeps, [])
        self.assertEqual(ctx.tone.offs, 0)

    def test_leaving_stops_the_tone(self):
        ctx = self.play(memory([1]), memory([2], kind=0x4F2B20))
        self.assertEqual(ctx.tone.offs, 1)


if __name__ == "__main__":
    unittest.main()
