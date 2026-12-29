"""The Skill Star: a short rising beep, in the middle, when the star in the
corner starts to pulse, just before the press that earns it. Sighted players
see that; the game's own sound only comes once it is got. A beep and no
speech, which would cover the beat. Change it in BEEP below.

It runs in watch(), so it never takes a poll from the screens."""

from game import skill_star
from verticalblank.screen import Screen

VOLUME = 0.3
NOTE = 0.06     # seconds per note
BEEP = (880, 1320)  # two notes going up


class SkillStar(Screen):
    name = "Skill Star"

    PULSE = 1.5     # the corner star is this big while it pulses

    def __init__(self):
        self.corner = skill_star.Corner()
        self.told = False       # beeped for this chance

    def watch(self, mem, ctx):
        size = self.corner.size(mem)
        if size is None or not self.corner.chance(mem):
            self.told = False
            return
        # once per chance: it pulses three times, then got or missed
        if size < self.PULSE or self.told:
            return
        self.told = True
        steps = [(NOTE * i, {"freq": f, "pan": 0.0, "volume": VOLUME, "shape": "sine"})
                 for i, f in enumerate(BEEP)]
        ctx.audio.plan_tone(steps + [(NOTE * len(BEEP), {"volume": 0})], label="skill star beep")
        ctx.log("Skill Star chance")
