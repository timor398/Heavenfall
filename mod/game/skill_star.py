"""The Skill Star: every rhythm game has one spot where a perfectly timed
press earns it. No speech here. docs/memory-map.md, "Skill Star".

From the code (001E78D8, the script's "star" command, 0xAE) and seen live in
Karate Man, 2026-11-28 (recordings/2026-11-28 skill star 2): the star
manager [0054F018] waits with +10 = 7; the star command sets +10 to a
number 0 to 5 and +14 to a countdown (frames, as a float) for the press;
when that runs out, +10 is 7 again and the star picture in the corner
starts to pulse: that is when it comes up for sighted players. The command
itself comes about 1.7 s earlier in Karate Man: far too early to be useful
(the user, 2026-11-28)."""

import struct

import system

MANAGER = system.VERSION.STAR_MANAGER
PHASE, COUNTDOWN = 0x10, 0x14
WAITING = 7


def chance(mem):
    """Is the star command's countdown running now? None when there is no
    star manager."""
    manager = mem.pointer(MANAGER)
    if not manager:
        return None
    countdown = struct.unpack("<f", mem.bytes(manager + COUNTDOWN, 4))[0]
    return mem.u8(manager + PHASE) != WAITING and countdown > 0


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
