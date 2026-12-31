"""The dev server's reports of the whole screen, for `dev view` and
`dev record`: the scene, all panes, all texts showing. Players never run
these. docs/research.md, "Views"."""

import re
import struct

import system
from game import panes, scene
from game.layers import Texts, screens

TALK_BOX = system.VERSION.TALK_BOX
MOST = 0x1000           # bytes of a scene object
SCREEN_BYTES, CLOSE_BYTES = 0x80, 0x400
PANE_FROM, PANE_TO = 0x1C, 0x48     # in a pane: place, turn, scale, size, flags, opacity


def scene_view(mem, ctx, args):
    """The dev server's "scene" view, to record while someone makes known
    presses: the scene object, the talk box, every screen drawn and its texts.
    close=4F3BC8,...: the kinds of screens to look at closely (more of their
    object, and each of their panes)."""
    close = {int(kind, 16) for kind in args.get("close", "").split(",") if kind.strip()}
    lines = []
    here = mem.follow(scene.CURRENT, scene.OBJECT, 0)
    if here:
        kind = mem.u32(here)
        size = min(mem.u32(here - 12), MOST) & ~3     # from the heap's block header
        lines.append("scene kind: %X at %X, %X bytes" % (kind, here, size))
        data = mem.bytes(here, size)
        for o in range(4, size, 4):
            lines.append("scene %X +%X: %s" % (kind, o, data[o:o + 4][::-1].hex()))
    talk = mem.u32(TALK_BOX) or None
    if talk:
        lines.append("talk at: %X" % talk)
        lines.append("talk label: %s" % mem.bytes(talk + 0x18, 0x21).split(b"\0")[0].decode("ascii", "replace"))
        for name, o, size in (("step", 4, 1), ("step before", 5, 1), ("lines", 0x44, 4),
                              ("shown", 0x48, 4), ("letters", 0x58, 2), ("paused", 0x5A, 1),
                              ("choice taken", 0x108, 4)):
            lines.append("talk %s: %d" % (name, mem.uint(talk + o, size)))
    for screen in screens(mem):
        kind = mem.u32(screen)
        data = mem.bytes(screen, CLOSE_BYTES if kind in close else SCREEN_BYTES)
        name = "screen %X" % kind
        lines.append("%s: drawn" % name)
        for o in range(0x10, len(data), 4):
            lines.append("%s +%X: %s" % (name, o, data[o:o + 4][::-1].hex()))
        if kind in close:
            for box, pane in panes.tree(mem, screen).items():
                lines.append("pane %X %s: %s" % (kind, box, mem.bytes(pane + PANE_FROM, PANE_TO - PANE_FROM).hex()))
    for (screen, box), words in Texts().read(mem).items():
        lines.append("text %s: %s" % (box, words))
    return "\n".join(lines)


PARENT, FLAGS, PLACE = 0x0C, 0x44, 0x20     # in a pane
PANE_NAME = re.compile(rb"[TPNWBLR][A-Za-z0-9_]{2,15}\0")


def panes_view(mem, ctx, args):
    """The dev server's "panes" view: every pane tree in the heap, with each
    text box's name, flags, place and words. Reads the whole heap (16 MB,
    about 70 ms with the search)."""
    start, size = system.SYSTEM.regions["heap"]
    heap = mem.bytes(start, size)
    found = {}
    for match in PANE_NAME.finditer(heap):
        pane = start + match.start() - panes.NAME
        if pane % 4 == 0 and pane >= start and mem.u32(pane) in panes.RODATA:
            found[pane] = mem.u32(pane)
    roots = {}
    for pane in found:
        top = pane
        for _ in range(30):
            parent = mem.u32(top + PARENT)
            if parent not in found:
                break
            top = parent
        roots.setdefault(top, []).append(pane)
    lines = ["%d panes in %d trees" % (len(found), len(roots))]
    for root, members in roots.items():
        lines.append("ROOT %08X %s vt %X flags %08X panes %d" % (
            root, panes.name(mem, root), found[root], mem.u32(root + FLAGS), len(members)))
        for pane in sorted(members):
            if found[pane] == panes.TEXT_BOX:
                x, y = struct.unpack("<2f", mem.bytes(pane + PLACE, 8))
                lines.append("   %08X %-18s flags %08X at %.0f,%.0f %r" % (
                    pane, panes.name(mem, pane), mem.u32(pane + FLAGS), x, y, panes.text(mem, pane)))
    return "\n".join(lines)


def texts_view(mem, ctx, args):
    """The dev server's "texts" view: every text showing, top screen first,
    as the screens read them: the screen object, the text box, the words."""
    found = Texts().read(mem)
    lines = ["%08X %s: %s" % (screen, name, words) for (screen, name), words in found.items()]
    return "\n".join(lines) if lines else "no texts showing"
