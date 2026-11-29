"""Sick Beats: a sound each time a virus laughs, from the place where it
must be hit a beat later. The game's laugh is the same for every place,
in the middle.

Two sounds to choose from (key L switches, and plays the one chosen; the
choice is remembered in the person's settings file, [megamix]
virus_sound):

- beep: a short beep (the first way, 2026-11-28).
- laugh: the game's own laugh, read from the game file (game/sounds.py),
  next to the game's own one in the middle.

Right: from the right. Left: from the left. Up: higher, in the middle.
Down: lower, in the middle. Change them in BEEPS and LAUGHS below.

A sound, not speech, so it runs in watch(), next to whatever screen reads
the texts (practice, pause). The mod looks 20 times a second, so the sound
comes up to about a tenth of a second after the game's laugh."""

from game import scene, sick_beats, sounds
from retroaccess import settings
from retroaccess.screen import Screen

SETTING = ("megamix", "virus_sound")
CHOICES = ("beep", "laugh")

VOLUME = 0.3
LENGTH = 0.08   # seconds
BEEPS = {
    sick_beats.RIGHT: {"freq": 660, "pan": 1.0},
    sick_beats.UP: {"freq": 990, "pan": 0.0},
    sick_beats.LEFT: {"freq": 660, "pan": -1.0},
    sick_beats.DOWN: {"freq": 440, "pan": 0.0},
}
LAUGH_VOLUME = 0.6
LAUGHS = {      # semitones: added to the game's own pitch
    sick_beats.RIGHT: {"semitones": 0, "pan": 1.0},
    sick_beats.UP: {"semitones": 7, "pan": 0.0},
    sick_beats.LEFT: {"semitones": 0, "pan": -1.0},
    sick_beats.DOWN: {"semitones": -7, "pan": 0.0},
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
        self.sound = "beep"     # a replay always has the beep; main.py loads the choice

    def load_setting(self):
        """The choice from the person's settings file (main.py, before the run)."""
        chosen = settings.get(*SETTING)
        if chosen in CHOICES:
            self.sound = chosen

    def switch(self, mem, ctx):
        """Key L: the other sound, played once (from the right) so it is heard."""
        self.sound = CHOICES[(CHOICES.index(self.sound) + 1) % len(CHOICES)]
        settings.remember(*SETTING, self.sound)
        ctx.log("KEY virus sound: " + self.sound)
        self.play(sick_beats.RIGHT, ctx)

    def laugh(self, ctx):
        """The game's laugh (samples, rate, key), or None (then the beep)."""
        try:
            return sounds.notes(*sick_beats.LAUGH_SOUND)[0]
        except (OSError, ValueError, KeyError, IndexError) as e:
            ctx.log("Sick Beats: no laugh from the game file (%s); the beep instead" % e)
            self.sound = "beep"
            return None

    def play(self, place, ctx):
        found = self.sound == "laugh" and self.laugh(ctx)
        if found:
            samples, rate, key = found
            laugh = LAUGHS[place]
            ctx.tone.play(samples, rate, pan=laugh["pan"], volume=LAUGH_VOLUME,
                          speed=2 ** ((key + laugh["semitones"]) / 12), label="virus laugh")
            return
        beep = dict(BEEPS[place], volume=VOLUME, shape="sine")
        ctx.tone.schedule([(0, beep), (LENGTH, {"volume": 0})], label="virus beep")

    def watch(self, mem, ctx):
        here = scene.current(mem, sick_beats.KIND)
        if here is None:
            if self.last is not None:
                ctx.tone.off()
            self.last = None
            return
        if self.last is None and self.sound == "laugh":
            self.laugh(ctx)     # read it now, not at the first laugh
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
                self.play(new[-1], ctx)
                ctx.log("virus: " + NAMES[new[-1]])
        self.last = now


SICK_BEATS = SickBeats()
