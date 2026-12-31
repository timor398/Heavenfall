"""The Skill Star: a short rising beep, in the middle, when the star in the
corner starts to pulse, just before the press that earns it. Sighted players
see that; the game's own sound only comes once it is got. A beep and no
speech, which would cover the beat. It has a switch and a volume in the
settings, which play it as an example. A player can put a sound of their own
in its place (paths.SKILL_STAR).

It runs in watch(), so it never takes a poll from the screens."""

import os

import paths
from game import skill_star
from settings import STAR_BEEP, STAR_BEEP_VOLUME
from verticalblank.screen import Screen

VOLUME = 0.3    # with the setting as it is at first
NOTE = 0.06     # seconds per note
BEEP = (880, 1320)  # two notes going up


class SkillStar(Screen):
    name = "Skill Star"

    PULSE = 1.5     # the corner star is this big while it pulses

    def __init__(self):
        self.corner = skill_star.Corner()
        self.told = False       # beeped for this chance
        self.example = False    # its settings were changed: play it once
        self.sounds = [paths.SKILL_STAR] if os.path.exists(paths.SKILL_STAR) else []     # else the notes
        STAR_BEEP.changed = STAR_BEEP_VOLUME.changed = self.play_example

    def play_example(self):
        self.example = True

    def beep(self, ctx):
        if self.sounds:
            ctx.audio.ping(sound=self.sounds[0], volume=STAR_BEEP_VOLUME.level)
            return
        volume = VOLUME * STAR_BEEP_VOLUME.value / STAR_BEEP_VOLUME.default
        steps = [(NOTE * i, {"freq": f, "pan": 0.0, "volume": volume, "shape": "sine"})
                 for i, f in enumerate(BEEP)]
        ctx.audio.plan_tone(steps + [(NOTE * len(BEEP), {"volume": 0})], label="skill star beep")

    def watch(self, mem, ctx):
        if self.example:
            self.example = False
            if STAR_BEEP.value:
                self.beep(ctx)
        size = self.corner.size(mem)
        if size is None or not self.corner.chance(mem):
            self.told = False
            return
        # once per chance: it pulses three times, then got or missed
        if size < self.PULSE or self.told:
            return
        self.told = True
        if not STAR_BEEP.value:
            ctx.log("Skill Star chance, its beep is off")
            return
        self.beep(ctx)
        ctx.log("Skill Star chance")
