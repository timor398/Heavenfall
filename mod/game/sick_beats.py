"""Sick Beats (scene 40 hex): where each virus laughs, a beat before it
must be hit. No sound here. docs/memory-map.md, "Sick Beats".

The scene object holds 8 viruses (+A4 on, a pointer each). A virus: +04 its
picture, +18 its colour, which is also the hits it still takes (0 blue,
1 pink, 2 black; below zero: gone), +1C its place.

A beat before each press (Tickflow command 103, code 003565F8) the virus
laughs (the sound SE_AGB_VIRUS_USHISHI, in the middle): its picture
switches to VirusUp0, 1 or 2 (by colour) and the game waits for the
direction of its place: 1 right, 2 up, 3 left, 4 down. A hit moves it one
place on (00206C20). From the code; the animation numbers are the order of
the animations in cellanim/agbVirus_v0 (virus.bccad: VirusMove0 to 2, then
VirusUp0 to 2)."""

import system

KIND = system.VERSION.SICK_BEATS_SCENE
VIRUSES, COUNT = 0xA4, 8
PICTURE, COLOUR, PLACE = 0x04, 0x18, 0x1C
ANIMATION = 0x0E        # in the picture: which animation plays (u16)
LAUGH = (3, 4, 5)       # VirusUp0, 1, 2
RIGHT, UP, LEFT, DOWN = 1, 2, 3, 4
# the laugh in the game file (game/sounds.py): its sound group and label
LAUGH_SOUND = ("GROUP_AGB_VIRUS.bcgrp", "se_agb_virus_ushishi")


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
