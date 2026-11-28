"""The Skill Star: a short rising beep, in the middle, the moment the star
chance comes up in a rhythm game (game/skill_star.py). Sighted players
see the star in the corner; the game's own sound only comes once it is
got. The user chose a tone over speech (2026-11-28), so it never covers
the beat. Change the beep in BEEP below.

A sound only, in watch(): it never takes a poll from the screens."""

from game import skill_star
from retroaccess.screen import Screen

VOLUME = 0.3
NOTE = 0.06     # seconds per note
BEEP = (880, 1320)  # two notes going up


class SkillStar(Screen):
    name = "Skill Star"

    def __init__(self):
        self.running = True     # as if already on when the mod starts: no beep mid-chance

    def watch(self, mem, ctx):
        now = bool(skill_star.chance(mem))
        if now and not self.running:
            steps = [(NOTE * i, {"freq": f, "pan": 0.0, "volume": VOLUME, "shape": "sine"})
                     for i, f in enumerate(BEEP)]
            ctx.tone.schedule(steps + [(NOTE * len(BEEP), {"volume": 0})], label="skill star beep")
            ctx.log("Skill Star chance")
        self.running = now
