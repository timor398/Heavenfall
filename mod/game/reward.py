"""The StreetPass reward screen (docs/memory-map.md, "StreetPass reward";
from the code, 2026-11-28, not yet seen live). No speech here.

The screen object's +10 is a list of its animations; its animations 1 and 2
("pattern_icon") are the two icons, whose frame is 0 coin, 1 copper, 2 gold,
3 silver. Where the frame each settled on is kept is still to find."""

import struct

import system

KINDS = range(0x4F5270, 0x4F52A4, 4)    # around the reward screen's function table


def view(mem, ctx, args):
    """The dev server's "reward" view (was tools/reward_icons.py): run while a
    reward shows, `dev view reward`. Every object of the reward screen's
    kinds in the heap, and its animations: the words holding 1, 2 or 3 as a
    float, and all of each animation's first 0x60 bytes. Reads the whole heap
    (16 MB): only when asked."""
    start, size = system.SYSTEM.regions["heap"]
    heap = mem.bytes(start, size)
    lines = []
    for kind in KINDS:
        want = struct.pack("<I", kind)
        at = heap.find(want)
        while at != -1:
            if at % 4 == 0:
                obj = start + at
                anims = mem.u32(obj + 0x10)
                lines.append("object %08X kind %X, animations at %08X" % (obj, kind, anims))
                if start <= anims < start + size:
                    for n in range(5):
                        anim = mem.u32(anims + 4 * n)
                        if start <= anim < start + size:
                            words = mem.bytes(anim, 0x60)
                            floats = struct.unpack("<24f", words)
                            lines.append("  animation %d at %08X kind %08X" % (n, anim, mem.u32(anim)))
                            lines.append("    " + " ".join("+%X=%g" % (4 * i, f) for i, f in enumerate(floats)
                                                           if f in (1.0, 2.0, 3.0)))
                            lines.append("    " + words.hex(" ", 4))
            at = heap.find(want, at + 1)
    return "\n".join(lines) if lines else "no reward screen objects"
