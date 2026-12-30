"""The Skill Star's beep (cues/skill_star.py): once for each chance, on made-up
sizes of the star."""

import os
import sys
import types
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_cursor import HAVE_GAME  # noqa: E402

if HAVE_GAME:
    from cues.skill_star import SkillStar
    from settings import STAR_BEEP, STAR_BEEP_VOLUME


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
        self.assertEqual(loud, [0.36])          # once
        STAR_BEEP.change(-1)                    # off: nothing to hear
        cue.watch(None, ctx)
        self.assertEqual(loud, [0.36])


if __name__ == "__main__":
    unittest.main()
