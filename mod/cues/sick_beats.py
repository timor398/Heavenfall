"""Sick Beats: the laugh of each virus tells the place where it must be hit a
beat later. The game's own laugh is the same for every place, in the middle;
this turns it while its virus waits, so it sounds right from its first moment.
Viruses that laugh together each get their own turn.

Right: from the right. Left: from the left. Up: higher, in the middle.
Down: lower, in the middle. Change them in TURNS below.

With the setting off every laugh is the game's own again, also when it is
turned off during the game.

A sound, not speech, so it runs in watch(), next to whatever screen reads
the texts (practice, pause)."""

from game import scene, sick_beats
from settings import SICK_BEATS
from verticalblank.memory import Settled
from verticalblank.screen import Screen

TURNS = {       # the laugh: side (0 left, 64 middle, 127 right), half steps higher
    sick_beats.RIGHT: (127, 0),
    sick_beats.UP: (64, 7),
    sick_beats.LEFT: (0, 0),
    sick_beats.DOWN: (64, -7),
}
NAMES = {sick_beats.RIGHT: "right", sick_beats.UP: "up", sick_beats.LEFT: "left",
         sick_beats.DOWN: "down"}     # for the log only


def laughing(virus):
    return virus is not None and virus[1] in sick_beats.LAUGH


def names(places):
    return ", ".join(NAMES.get(place, "place %d" % place) for place in places) or "nowhere"


class SickBeats(Screen):
    name = "Sick Beats"

    def __init__(self):
        self.last = None    # each virus on the last poll; None: not in the scene
        self.next = Settled()   # which turn the next laugh takes, and the places of the next laughs
        self.turned = ()    # the places the next laughs were last turned to
        self.known = True   # was the laugh found in memory on the last poll

    def watch(self, mem, ctx):
        here = scene.current(mem, sick_beats.KIND)
        if here is None:
            self.last, self.turned = None, ()
            self.next.reset()
            return
        if not SICK_BEATS.value:
            self.last, self.turned = None, ()
            self.next.reset()
            for addr, data in sick_beats.middle_writes(mem):
                ctx.write(addr, data, "the game's own laughs again")
            return
        self.check(ctx, sick_beats.viruses(mem, here))
        self.turn(mem, ctx, here)

    def check(self, ctx, viruses):
        """Log each laugh, and whether no laugh was turned to its place."""
        if self.last is not None:
            # a laugh starts: the picture switches to laughing, or it laughs at a new place
            for virus, before in zip(viruses, self.last):
                if laughing(virus) and virus != before and virus[0] in TURNS:
                    ctx.log("virus: " + NAMES[virus[0]])
                    if virus[0] not in self.turned:
                        ctx.log("Sick Beats: laughed %s, but the laughs were turned %s"
                                % (NAMES[virus[0]], names(self.turned)))
        self.last = viruses

    def turn(self, mem, ctx, here):
        """Turn the next laughs, each to the place of its virus."""
        # A script is past its laugh a moment before the game reads the score of it.
        # So the turns are only written when all is the same one poll later.
        settled = self.next.update((sick_beats.next_turn(mem), sick_beats.next_laughs(mem, here)))
        if settled is None or not any(place in TURNS for place in settled[1]):
            return      # the first look, none is coming, or it is still on its way in
        first, places = settled
        writes = sick_beats.score_writes(mem, first, [TURNS.get(place) for place in places])
        if writes is None:
            if self.known:
                ctx.log("Sick Beats: the laugh is not where it should be in the sound file")
            self.known = False
            return
        self.known, self.turned = True, places
        for addr, data in writes:
            ctx.write(addr, data, "laughs from turn %d: %s" % (first, names(places)))
