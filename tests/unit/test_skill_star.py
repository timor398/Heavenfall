"""The Skill Star's beep (cues/skill_star.py): once for each chance, on made-up
sizes of the star."""

import os
import struct
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from made_up import HAVE_GAME  # noqa: E402

if HAVE_GAME:
    import paths
    from cues.skill_star import SkillStar
    from game import animations, layers, panes, skill_star
    from settings import STAR_BEEP, STAR_BEEP_VOLUME
    from verticalblank.memory import Memory


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class SkillStarTests(unittest.TestCase):
    def beeps(self, polls):
        """At which polls it beeps, for (size, is there a chance) at each."""
        cue, out = SkillStar(), []
        for n, (size, chance) in enumerate(polls):
            cue.corner = types.SimpleNamespace(size=lambda mem, size=size: size,
                                               chance=lambda mem, chance=chance: chance)
            audio = types.SimpleNamespace(plan_tone=lambda steps, label, n=n: out.append(n))
            cue.watch(None, types.SimpleNamespace(audio=audio, log=lambda text: None))
        return out

    def test_one_beep_for_the_three_pulses_of_a_chance(self):
        rest, waits, pulse, got = (0.9, False), (0.9, True), (1.95, True), (1.95, False)
        chance = [rest, waits, pulse, waits, pulse, waits, pulse, got, rest]
        self.assertEqual(self.beeps(chance), [2])
        self.assertEqual(self.beeps(chance + chance), [2, 11])      # the game played again
        self.assertEqual(self.beeps([(None, False), rest, got]), [])
        self.addCleanup(setattr, STAR_BEEP, "value", STAR_BEEP.default)
        STAR_BEEP.value = False
        self.assertEqual(self.beeps(chance), [])

    def test_an_example_when_its_volume_changes(self):
        for option in (STAR_BEEP, STAR_BEEP_VOLUME):
            self.addCleanup(setattr, option, "value", option.default)
        cue, loud = SkillStar(), []
        cue.corner = types.SimpleNamespace(size=lambda mem: None)
        audio = types.SimpleNamespace(plan_tone=lambda steps, label: loud.append(round(steps[0][1]["volume"], 2)))
        ctx = types.SimpleNamespace(audio=audio, log=lambda text: None)
        cue.watch(None, ctx)
        self.assertEqual(loud, [])
        STAR_BEEP_VOLUME.change(1)
        cue.watch(None, ctx)
        cue.watch(None, ctx)
        self.assertEqual(loud, [0.33])          # once
        STAR_BEEP_VOLUME.change(-20)            # down to nothing
        cue.watch(None, ctx)
        STAR_BEEP.change(-1)                    # off: nothing to hear
        cue.watch(None, ctx)
        self.assertEqual(loud, [0.33, 0.0])

    def test_a_sound_of_the_player(self):
        played = []
        with mock.patch.object(paths, "SKILL_STAR", __file__):      # any file that exists
            cue = SkillStar()
        cue.beep(types.SimpleNamespace(audio=types.SimpleNamespace(ping=lambda **sound: played.append(sound))))
        self.assertEqual(played, [{"sound": __file__, "volume": 0.5}])
        self.assertEqual(cue.sounds, [__file__])        # read before the start

    def test_what_the_game_shows(self):
        """The corner star's size, and its animation that says there is a chance."""
        manager, screen, star, listed, ready = (0x08000000 + 0x1000 * n for n in range(5))
        for name, fake in (("tree", lambda mem, at: {skill_star.STAR_PANE: star}), ("named", lambda *args: True)):
            self.addCleanup(setattr, panes, name, getattr(panes, name))
            setattr(panes, name, fake)

        def corner(on, chance):
            def put(*values):
                data = bytearray(0x100)
                for at, value in values:
                    data[at:at + 4] = value if isinstance(value, bytes) else value.to_bytes(4, "little")
                return bytes(data)
            mem = Memory([
                (skill_star.MANAGER, put((0, manager))), (manager, put((skill_star.SCREEN, screen))),
                (screen, put((layers.ON, on), (animations.LIST, listed), (animations.COUNT, 4))),
                (star, put((layers.MATRIX, struct.pack("<f", 1.5)))),
                (listed, put((4 * skill_star.READY, ready))), (ready, put((animations.ON, chance)))])
            picture = skill_star.Corner()
            return picture.size(mem), picture.chance(mem) if picture.screen else None
        self.assertEqual(corner(on=1, chance=1), (1.5, True))
        self.assertEqual(corner(on=1, chance=0), (1.5, False))
        self.assertEqual(corner(on=0, chance=0), (None, None))


if __name__ == "__main__":
    unittest.main()
