"""The map on the game list: a picture on the lower screen that a touch button
opens and closes (docs/memory-map.md, "The map"). It has no text. No speech
here."""

import struct
from collections import namedtuple

import system
from game import animations, scene

MAP = 0x23C                             # in the list's scene: the map's screen
WORLD, ROW, ON_THE_WAY = 0x48, 0x4C, 0x50   # in it: where the player's figure stands
CLEARED, OPEN = 2, 3                    # its animations: how far it is drawn, and the one that opens it
FIRST_IN_HEAVEN, ALL_OF_HEAVEN = 11, 16     # CLEARED counts on from earth (0 to 10) to heaven

# world: 0 earth, 1 heaven. row: of the land the player is at, None on the way
# to the other world. drawn: how far the map is drawn, counted in that world.
Shown = namedtuple("Shown", "world row drawn")
WHOLE = (FIRST_IN_HEAVEN - 1, ALL_OF_HEAVEN - FIRST_IN_HEAVEN)     # drawn, when a world is complete


def is_open(mem, here):
    """Is the map open, or opening, in the game list's scene?"""
    at = mem.pointer(here + MAP)
    return at is not None and animations.is_on(mem, at, OPEN)


def shown(mem):
    """What the open map shows, None while it is closed."""
    here = scene.current(mem, system.VERSION.LIST_SCENE)
    if here is None or not is_open(mem, here):
        return None
    at = mem.u32(here + MAP)
    world = mem.u32(at + WORLD)
    cleared = mem.u32(mem.u32(at + animations.LIST) + 4 * CLEARED)
    frame = round(struct.unpack("<f", mem.bytes(cleared + animations.FRAME, 4))[0])
    return Shown(world, None if mem.u8(at + ON_THE_WAY) else mem.u32(at + ROW),
                 frame - FIRST_IN_HEAVEN if world else frame)
