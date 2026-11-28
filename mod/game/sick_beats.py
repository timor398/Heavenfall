"""Sick Beats (scene 40 hex): where each virus is. No sound here.
docs/memory-map.md, "Sick Beats".

The scene object holds 8 viruses (+A4 on, a pointer each). A virus: +18 its
colour (0 blue, 1 pink, 2 black; below zero: not in use), +1C its step:
0 waiting, 1 in the pipe, then one step per dash (Tickflow command 102):
2 right, 3 up, 4 left, 5 down, 6 it goes in. From the code (00206828, the
dash; 003567B0, the scene's Tickflow commands)."""

import system

KIND = system.VERSION.SICK_BEATS_SCENE
VIRUSES, COUNT = 0xA4, 8
COLOUR, STEP = 0x18, 0x1C
RIGHT, UP, LEFT, DOWN = 2, 3, 4, 5


def steps(mem, scene):
    """Each virus's step, in their order in the scene; None for one not in
    use (or not readable)."""
    out = []
    for i in range(COUNT):
        virus = mem.follow(scene + VIRUSES + 4 * i, 0)
        if virus is None or mem.u32(virus + COLOUR) >= 0x80000000:
            out.append(None)
        else:
            out.append(mem.u8(virus + STEP))
    return out
