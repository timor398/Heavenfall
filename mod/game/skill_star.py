"""The Skill Star: every rhythm game has one spot where a perfectly timed
press earns it. No speech here. docs/memory-map.md, "Skill Star".

For sighted players that is when the star picture in the corner starts to
pulse: it rests at 0.90 of its size and jumps to about 1.95. Read from the
picture, because not every game uses the star manager's countdown."""

import struct

import system
from game import animations, layers, panes

MANAGER = system.VERSION.STAR_MANAGER
SCREEN, PHASE, COUNTDOWN = 0x04, 0x10, 0x14     # in the manager
STAR_PANE = "P_star_00"         # the picture in the corner
READY = 3                       # its animation "star_ready"


class Corner:
    """The corner star picture. Its pane is looked up once per star screen
    (and again if the screen's panes are rebuilt), then read each poll."""

    def __init__(self):
        self.screen = self.layout = self.pane = None

    def size(self, mem):
        """How big the corner star is drawn now (0.90 while it waits); None
        when no star screen is on."""
        manager = mem.pointer(MANAGER)
        screen = manager and mem.pointer(manager + SCREEN)
        if not screen or not mem.u8(screen + layers.ON):
            return None
        layout = mem.u32(screen + panes.LAYOUT)
        if ((screen, layout) != (self.screen, self.layout) or not self.pane
                or not panes.named(mem, self.pane, STAR_PANE)):
            self.screen, self.layout = screen, layout
            self.pane = panes.tree(mem, screen).get(STAR_PANE)
            if not self.pane:
                return None
        return struct.unpack("<f", mem.bytes(self.pane + layers.MATRIX, 4))[0]

    def chance(self, mem):
        """Is it time to earn the star? The game plays "star_ready" from the
        chance's start until the star is got or missed."""
        return any(number == READY for number, _at in animations.attached(mem, self.screen))


def view(mem, ctx, args):
    """The dev server's "star" view: every pane with "star" in its name that
    shows, with place, scale and opacity; the manager's fields; the texts that
    show, for timing."""
    now = []
    for screen in layers.screens(mem):
        found = panes.tree(mem, screen)
        for name in sorted(n for n in found if "star" in n.lower()):
            pane = found[name]
            if layers.shows(mem, pane):
                x, y = layers.place(mem, pane)
                m = struct.unpack("<8f", mem.bytes(pane + layers.MATRIX, 32))
                now.append("screen %X %s at (%d, %d) scale %.2f alpha %d" % (
                    mem.u32(screen), name, x, y, m[0], mem.bytes(pane + layers.FLAGS, 2)[1]))
    star = mem.pointer(MANAGER)
    if star:
        screen = mem.pointer(star + SCREEN)
        now.append("manager: phase %d, countdown %.1f, screen on %s" % (
            mem.u8(star + PHASE), struct.unpack("<f", mem.bytes(star + COUNTDOWN, 4))[0],
            mem.u8(screen + layers.ON) if screen else "-"))
    words = sorted("%s: %s" % (k[1], w) for k, w in layers.Texts().read(mem).items())
    return "\n".join(now + words)
