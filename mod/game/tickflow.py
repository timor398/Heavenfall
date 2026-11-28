"""The game's script runner (Tickflow, the language of its scripts: every
rhythm game and story scene is one; docs/resources.md). Where a script is,
and where it goes back to. No speech here. docs/memory-map.md, "Tickflow".

A runner object (kind SCRIPT_RUNNER, in the heap) holds the script it runs
now (+0C start, +14 position in 4-byte words) and the places to go back to,
one per call made (+68 on, 8 bytes each: start, position after the call).
Seen live in the drum lesson, 2026-11-28."""

import struct

import system

KIND = system.VERSION.SCRIPT_RUNNER
NOW_START, NOW_AT = 0x0C, 0x14
BACK, BACK_SLOTS = 0x68, 16
LESSON, LESSON_RETURN = system.VERSION.LESSON, system.VERSION.LESSON_RETURN


def runners(mem):
    """Addresses of the script runners in the heap. Reads the whole heap
    (about 16 MB, a few milliseconds): only on a key press."""
    start, size = system.SYSTEM.regions["heap"]
    heap = mem.bytes(start, size)
    want, found, at = struct.pack("<I", KIND), [], heap.find(struct.pack("<I", KIND))
    while at != -1:
        if at % 4 == 0:
            found.append(start + at)
        at = heap.find(want, at + 1)
    return found


def places(mem, runner, script):
    """Addresses of the words saying where this runner is in a script: the
    position now (if it runs that script now) and in each place to go back
    to that is in that script."""
    out = []
    if mem.u32(runner + NOW_START) == script:
        out.append(runner + NOW_AT)
    for slot in range(BACK_SLOTS):
        if mem.u32(runner + BACK + 8 * slot) == script:
            out.append(runner + BACK + 8 * slot + 4)
    return out


def lesson_end_writes(mem):
    """(address, bytes) that send the drum lesson to its last instruction (a
    return): it then ends the game's own way. Empty when it isn't running."""
    end = ((LESSON_RETURN - LESSON) // 4).to_bytes(4, "little")
    return [(at, end) for runner in runners(mem) for at in places(mem, runner, LESSON)
            if mem.u32(at) != (LESSON_RETURN - LESSON) // 4]
