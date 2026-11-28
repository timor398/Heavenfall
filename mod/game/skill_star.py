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
