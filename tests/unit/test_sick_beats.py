"""The Sick Beats beep (cues/sick_beats.py) on made-up memory: a beep from
the virus's place each time it laughs, none for other animations, none on
the first look at the scene, and none outside it."""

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
    from verticalblank.memory import Memory

HOLDER, SCENE_AT, VIRUS_AT, PICTURE_AT = 0x08100000, 0x08200000, 0x08300000, 0x08400000
LAUGH, HIT = 3, 14


class Audio:
    def __init__(self):
        self.beeps, self.offs = [], 0

    def plan_tone(self, changes, label=None):
        self.beeps.append(changes[0][1])

    def stop_tone(self):
        self.offs += 1


class Ctx:
    def __init__(self):
        self.audio, self.lines = Audio(), []

    def log(self, words):
        self.lines.append(words)


def memory(viruses, kind=None):
    """The current scene (Sick Beats unless kind) with viruses: (place,
    animation) each, None for one not in use."""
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
                   (VIRUS_AT, bytes(virus_bytes)), (PICTURE_AT, bytes(pictures))])


@unittest.skipUnless(HAVE_GAME, "needs the game file (the version)")
class SickBeatsTests(unittest.TestCase):
    def play(self, *memories):
        cue, ctx = SickBeats(), Ctx()
        for mem in memories:
            cue.watch(mem, ctx)
        return ctx

    def test_each_laugh(self):
        ctx = self.play(memory([(1, 0)]), memory([(1, LAUGH)]), memory([(2, HIT)]),
                        memory([(2, LAUGH)]), memory([(3, HIT)]), memory([(3, LAUGH)]),
                        memory([(4, HIT)]), memory([(4, LAUGH)]), memory([(4, LAUGH)]))
        self.assertEqual([(b["pan"], b["freq"]) for b in ctx.audio.beeps],
                         [(1.0, 660), (0.0, 990), (-1.0, 660), (0.0, 440)])
        self.assertEqual([line for line in ctx.lines if line.startswith("virus:")],
                         ["virus: right", "virus: up", "virus: left", "virus: down"])

    def test_quiet_on_first_look(self):
        ctx = self.play(memory([(1, LAUGH)]), memory([(1, LAUGH)]))
        self.assertEqual(ctx.audio.beeps, [])

    def test_second_virus(self):
        ctx = self.play(memory([(2, LAUGH), None]), memory([(2, LAUGH), (1, 0)]),
                        memory([(2, LAUGH), (1, LAUGH + 2)]))
        self.assertEqual([b["pan"] for b in ctx.audio.beeps], [1.0])

    def test_other_scene(self):
        ctx = self.play(memory([(1, 0)], kind=0x4F2B20), memory([(1, LAUGH)], kind=0x4F2B20))
        self.assertEqual(ctx.audio.beeps, [])
        self.assertEqual(ctx.audio.offs, 0)

    def test_leaving_stops_the_tone(self):
        ctx = self.play(memory([(1, 0)]), memory([(1, LAUGH)], kind=0x4F2B20))
        self.assertEqual(ctx.audio.offs, 1)


if __name__ == "__main__":
    unittest.main()
