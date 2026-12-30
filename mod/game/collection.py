"""What the player has collected, and the menus that show it: the badges, the
mascots and the memories. Which one the cursor is on, and the game's own
words for it. No speech here. docs/memory-map.md, "The words of the
other menus".

The words are looked up by number in the game's own tables, as its own code
does (002424C0, 001829C4)."""

import struct
from collections import namedtuple

import system
from game import cursor, medals, places, scene
from game.language import game_text
from game.places import label_at

V = system.VERSION

# The badges and the mascots: a grid of numbers, a byte per number in the file.
# in_hand: a byte that is on in the player's hands, and the one after it on
# once the menu is being left.
Grid = namedtuple("Grid", "kind size numbers states in_hand column row")
BADGES = Grid(V.BADGE_SCENE, V.BADGE_GRID, V.BADGE_NUMBERS, 0x2DCC, 0x100, 0x104, 0x108)
MASCOTS = Grid(V.MASCOT_SCENE, V.MASCOT_GRID, V.MASCOT_NUMBERS, 0x2DE0, 0xFC, 0x100, 0x104)
HIDDEN, HINT = 0, 1         # the states of a badge: "???", how to get it; from 2 on it is won


def in_hand(mem, here, flag):
    return bool(mem.u8(here + flag)) and not mem.u8(here + flag + 1)


def in_grid(mem, grid):
    """(number, state) the cursor is on in the badges or the mascots, None
    while the menu isn't in the player's hands."""
    here, played = scene.current(mem, grid.kind), medals.file(mem)
    if here is None or played is None or not in_hand(mem, here, grid.in_hand):
        return None
    number = mem.u8(grid.numbers + mem.u32(here + grid.row) * mem.u32(grid.size) + mem.u32(here + grid.column))
    return number, mem.u8(played + grid.states + number)


def badge(mem):
    """The label of the chosen badge's words, or None."""
    found = in_grid(mem, BADGES)
    if found is None:
        return None
    number, state = found
    if state == HIDDEN:
        return "badge_info_Hidden"
    return label_at(mem, (V.BADGE_HINTS if state == HINT else V.BADGE_NAMES) + 4 * number)


def mascot(mem):
    """The labels of the chosen mascot's name and description, or None."""
    found = in_grid(mem, MASCOTS)
    if found is None:
        return None
    number, state = found
    if state == HIDDEN:
        return "mascot_name_Hidden", "mascot_info_Hidden"
    return label_at(mem, V.MASCOT_NAMES + 4 * number), label_at(mem, V.MASCOT_ABOUTS + 4 * number)


MEMORY_IN_HAND, MEMORY_OPEN = 0xB4, 0xB6    # in the memories' scene; a byte per film


def memory(mem):
    """The labels of the chosen film's name and description, or None."""
    here = scene.current(mem, V.MEMORIES_SCENE)
    if here is None or not in_hand(mem, here, MEMORY_IN_HAND):
        return None
    at = mem.u32(here + cursor.MEMORY)
    if at >= cursor.MEMORIES:
        return None
    if not mem.u8(here + MEMORY_OPEN + at):
        return "movie_caption_NotOpen", "movie_info_NotOpen"
    return label_at(mem, V.MEMORY_NAMES + 4 * at), label_at(mem, V.MEMORY_ABOUTS + 4 * at)
