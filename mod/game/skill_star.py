"""The Skill Star: every rhythm game has one spot where a perfectly timed
press earns it. No speech here. docs/memory-map.md, "Skill Star".

From the code (001E78D8, the script's "star" command, 0xAE) and seen live in
Karate Man, 2026-11-28 (recordings/2026-11-28 skill star 2): the star
manager [0054F018] waits with +10 = 7; the star command sets +10 to a
number 0 to 5 and +14 to a countdown (frames, as a float) for the press;
when that runs out, +10 is 7 again and the star picture in the corner
starts to pulse: that is when it comes up for sighted players. The command
itself comes about 1.7 s earlier in Karate Man: far too early to be useful
(the user, 2026-11-28).

Not every game uses that countdown: Frog Hop (and Ringside, the user,
2026-12-06) never touch the manager, yet the corner star pulses the same
way (recordings/2026-12-06 frog hop star). So the moment is read from the
corner star picture itself, P_star_00 on the star screen (the manager's +4):
it rests at 0.90 of its size and jumps to about 1.95 when it pulses, the
same poll the countdown ends in Karate Man (recordings/2026-11-28 skill
star 2)."""

import struct

import system

MANAGER = system.VERSION.STAR_MANAGER
PHASE, COUNTDOWN = 0x10, 0x14


SCREEN = 0x04                   # in the manager: the star screen
STAR_PANE = "P_star_00"         # the corner star picture


class Corner:
    """The corner star picture. Its pane is looked up once per star screen
    (and again if the screen's panes are rebuilt), then read each poll."""

    def __init__(self):
        self.screen = self.layout = self.pane = None

    def size(self, mem):
        """How big the corner star is drawn now (0.90 while it waits); None
        when no star screen is on."""
        from game import layers, panes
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


_view_texts = None


def view(mem, ctx, args):
    """The dev server's "star" view (was tools/watch_star.py): every star pane
    that shows (in every screen drawn whose layout has panes with "star" in
    their name: the shared star, cmn_star), with place, scale and opacity;
    the manager's fields; the texts that show, for timing. For recording:
    `dev record star --whole --folder "<date> <what>"`."""
    global _view_texts
    from game import layers, panes
    if _view_texts is None:
        _view_texts = layers.Texts()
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
        now.append("manager +10 %d +14 %.1f, screen +38 %s" % (
            mem.u8(star + PHASE), struct.unpack("<f", mem.bytes(star + COUNTDOWN, 4))[0],
            mem.u8(mem.u32(star + 4) + 0x38) if mem.pointer(star + 4) else "-"))
    words = sorted("%s: %s" % (k[1], w) for k, w in _view_texts.read(mem).items())
    return "\n".join(now + words)
