"""Sick Beats: a short beep each time a virus laughs, from the place where
it must be hit a beat later. The game's laugh is the same for every place,
in the middle.

Right: from the right. Left: from the left. Up: higher, in the middle.
Down: lower, in the middle. Change the beeps in BEEPS below.

A sound, not speech, so it runs in watch(), next to whatever screen reads
the texts (practice, pause). The mod looks 20 times a second, so a beep
comes up to about a tenth of a second after the game's laugh."""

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


def laughing(virus):
    return virus is not None and virus[1] in sick_beats.LAUGH


class SickBeats(Screen):
    name = "Sick Beats"

    def __init__(self):
        self.last = None    # each virus on the last poll; None: not in the scene
        self.seen = set()   # animation numbers logged (to check LAUGH live)

    def watch(self, mem, ctx):
        here = scene.current(mem, sick_beats.KIND)
        if here is None:
            if self.last is not None:
                ctx.tone.off()
            self.last = None
            return
        now = sick_beats.viruses(mem, here)
        for virus in now:
            if virus is not None and virus[1] not in self.seen:
                self.seen.add(virus[1])
                ctx.log("Sick Beats: animation %d seen (place %d)" % (virus[1], virus[0]))
        if self.last is None:
            ctx.log("Sick Beats: viruses %s" % now)
        else:
            # a laugh starts: the picture switches to laughing, or it laughs at a new place
            new = [virus[0] for virus, before in zip(now, self.last)
                   if laughing(virus) and virus != before and virus[0] in BEEPS]
            if new:
                beep = dict(BEEPS[new[-1]], volume=VOLUME, shape="sine")
                ctx.tone.schedule([(0, beep), (LENGTH, {"volume": 0})], label="virus beep")
                ctx.log("virus: " + NAMES[new[-1]])
        self.last = now
