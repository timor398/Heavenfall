"""Sick Beats (scene 40 hex): where each virus laughs, a beat before it
must be hit. No sound here. docs/memory-map.md, "Sick Beats".

A beat before each press the virus laughs: its picture switches to VirusUp0,
1 or 2, and the game waits for the direction of its place. Its colour is also
the hits it still takes: 0 blue, 1 pink, 2 black, below zero gone."""

import system

KIND = system.VERSION.SICK_BEATS_SCENE
VIRUSES, COUNT = 0xA4, 8        # in the scene: a pointer to each
PICTURE, COLOUR, PLACE = 0x04, 0x18, 0x1C       # in a virus
ANIMATION = 0x0E        # in the picture: which animation plays (u16), in the order of virus.bccad
LAUGH = (3, 4, 5)       # VirusUp0, 1, 2
RIGHT, UP, LEFT, DOWN = 1, 2, 3, 4


def viruses(mem, scene):
    """Each virus, in their order in the scene: (place, its animation), or
    None for one not in use (or not readable)."""
    out = []
    for i in range(COUNT):
        virus = mem.follow(scene + VIRUSES + 4 * i, 0)
        picture = virus is not None and mem.follow(virus + PICTURE, 0)
        if not picture or mem.u32(virus + COLOUR) >= 0x80000000:
            out.append(None)
        else:
            out.append((mem.u8(virus + PLACE), mem.u16(picture + ANIMATION)))
    return out
