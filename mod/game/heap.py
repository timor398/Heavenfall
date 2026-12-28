"""Finding objects in the game's heap. No speech here."""

import struct

import system


def holding(mem, values):
    """[(value, address)] of every word in the heap that holds one of these
    values, in the order of the values. An object starts with its kind, so
    its kind finds it. Reads the whole heap (16 MB, tens of ms with the
    search): not for every poll."""
    start, size = system.SYSTEM.regions["heap"]
    heap = mem.bytes(start, size)
    found = []
    for value in values:
        want = struct.pack("<I", value)
        at = heap.find(want)
        while at != -1:
            if at % 4 == 0:
                found.append((value, start + at))
            at = heap.find(want, at + 1)
    return found
