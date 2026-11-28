"""Sick Beats: a short beep each time a virus dashes, from where it is now.
The game's own dash sound is the same in every direction, in the middle.

Right: from the right. Left: from the left. Up: higher, in the middle.
Down: lower, in the middle. Nothing when it goes in (the game has its own
sound for that). Change the beeps in BEEPS below.

A sound, not speech, so it runs in watch(), next to whatever screen reads
the texts (practice, pause). The mod looks 20 times a second, so a beep
comes up to about a tenth of a second after the game's dash sound."""

from game import scene, sick_beats
from retroaccess.screen import Screen

VOLUME = 0.3
LENGTH = 0.08   # seconds
BEEPS = {
    sick_beats.RIGHT: {"freq": 660, "pan": 1.0},
    sick_beats.UP: {"freq": 990, "pan": 0.0},
    sick_beats.LEFT: {"freq": 660, "pan": -1.0},
    sick_beats.DOWN: {"freq": 440, "pan": 0.0},
}
NAMES = {sick_beats.RIGHT: "right", sick_beats.UP: "up", sick_beats.LEFT: "left",
         sick_beats.DOWN: "down"}     # for the log only


class SickBeats(Screen):
    name = "Sick Beats"

    def __init__(self):
        self.last = None    # each virus's step on the last poll; None: not in the scene

    def watch(self, mem, ctx):
        here = scene.current(mem, sick_beats.KIND)
        if here is None:
            if self.last is not None:
                ctx.tone.off()
            self.last = None
            return
        steps = sick_beats.steps(mem, here)
        if self.last is None:
            ctx.log("Sick Beats: viruses at steps %s" % steps)
        else:
            moved = [step for step, before in zip(steps, self.last)
                     if step != before and step in BEEPS]
            if moved:
                beep = dict(BEEPS[moved[-1]], volume=VOLUME, shape="sine")
                ctx.tone.schedule([(0, beep), (LENGTH, {"volume": 0})], label="virus beep")
                ctx.log("virus: " + NAMES[moved[-1]])
        self.last = steps
