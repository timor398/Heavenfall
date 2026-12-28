"""The StreetPass reward screen (docs/memory-map.md, "StreetPass reward").
Only a view for research: its pictures have no words yet. No speech here.

Animations 1 and 2 of the screen ("pattern_icon") are the two icons, whose
frame is 0 coin, 1 copper, 2 gold, 3 silver. Unknown: where the frame is kept."""

import struct

import system
from game import heap

KINDS = range(0x4F5270, 0x4F52A4, 4)    # around the reward screen's function table
ANIMATIONS = 0x10       # in the screen: pointer to the list of its animations


def view(mem, ctx, args):
    """The dev server's "reward" view, for while a reward shows. Every object
    of the reward screen's kinds in the heap, and its animations: the words
    holding 1, 2 or 3 as a float, and each animation's first 0x60 bytes. Reads
    the whole heap."""
    lines = []
    for kind, screen in heap.holding(mem, KINDS):
        animations = mem.u32(screen + ANIMATIONS)
        lines.append("object %08X kind %X, animations at %08X" % (screen, kind, animations))
        if in_heap(animations):
            for n in range(5):
                lines += animation(mem, n, mem.u32(animations + 4 * n))
    return "\n".join(lines) if lines else "no reward screen objects"


def in_heap(address):
    start, size = system.SYSTEM.regions["heap"]
    return start <= address < start + size


def animation(mem, n, at):
    """The lines about one of the screen's animations."""
    if not in_heap(at):
        return []
    data = mem.bytes(at, 0x60)
    numbers = " ".join("+%X=%g" % (4 * i, number) for i, number in enumerate(struct.unpack("<24f", data))
                       if number in (1.0, 2.0, 3.0))
    return ["  animation %d at %08X kind %08X" % (n, at, mem.u32(at)),
            "    " + numbers, "    " + data.hex(" ", 4)]
