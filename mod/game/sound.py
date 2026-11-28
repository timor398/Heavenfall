"""Sounds that are playing (docs/memory-map.md, "Sounds playing"). From the
code, 2026-11-28: the game sets a sound's volume through 0027BA08(player, 0,
frames, handle) with the volume in s0, and for a sound already playing it
writes the sound object's volume slide: +B8 the volume it starts from, +BC
the volume it goes to, +C0 in how many frames, +C4 frames gone. The game's
own sound code then moves the volume along. +B0 is the sound's number.
No speech here."""

import struct

import system

NUMBER, START, TARGET, FRAMES, GONE = 0xB0, 0xB8, 0xBC, 0xC0, 0xC4


def playing(mem, number):
    """Addresses of sound objects in the heap playing this sound number (its
    volume a sane number). Reads the whole heap: only on a key press."""
    start, size = system.SYSTEM.regions["heap"]
    heap = mem.bytes(start, size)
    want, found = struct.pack("<I", number), []
    at = heap.find(want)
    while at != -1:
        obj = at - NUMBER
        if at % 4 == 0 and obj >= 0 and obj + GONE + 4 <= size:
            volume, target = struct.unpack_from("<2f", heap, obj + START)
            frames = struct.unpack_from("<I", heap, obj + FRAMES)[0]
            if 0.0 <= volume <= 4.0 and 0.0 <= target <= 4.0 and frames < 100000:
                found.append(start + obj)
        at = heap.find(want, at + 1)
    return found


def fade_out_writes(mem, number, frames):
    """(address, bytes) that fade this sound to silence over some frames, the
    game's own way: the volume slide goes to 0. The sound plays on silently
    until it ends by itself."""
    out = []
    for obj in playing(mem, number):
        out += [(obj + TARGET, struct.pack("<f", 0.0)), (obj + FRAMES, struct.pack("<I", frames)),
                (obj + GONE, struct.pack("<I", 0))]
    return out
