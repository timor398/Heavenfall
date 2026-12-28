"""What the player has collected, and the menus that show it: the museum, the
badges, the mascots and the memories. Which one the cursor is on, and the
game's own words for it. No speech here. docs/memory-map.md, "The words of the
other menus".

The words are looked up by number in the game's own tables, as its own code
does (00241FC8, 0024AA4C, 002424C0, 001829C4)."""

from collections import namedtuple

import system
from game import cursor, medals, places, scene
from game.language import game_text
from game.places import label_at

V = system.VERSION
COFFEE = "coffee.msbt"

# The museum. Its rows are a table, which the shop uses too: how many games a
# row has, their numbers, the label of its name, and its land on the game list
# (a gate is open when that is).
ROWS, ROW_SIZE = 0x1D, 0x1C
ROW_GAMES, ROW_NAME, ROW_WORLD, ROW_LAND = 4, 0x10, 0x14, 0x18
STEP, ROW, PLACE = 0xAC, 0xB0, 0xBC     # in the museum's scene (its update, 00198094)
ENTERING, CHOOSING, LEAVING = 0, 1, {6, 8}      # the steps; any other after CHOOSING: a game is open
GATE_ROWS = {0x68: 0, 0x69: 1, 0x6A: 2, 0x6B: 3}    # a gate's number in a row -> its game (00261ABC)
PLAYED, GATE_OPEN = 2, 5    # a game's name shows from this state on, a gate's from this state of its land

Exhibit = namedtuple("Exhibit", "row place count number")


def row_address(row):
    return V.MUSEUM_ROWS + ROW_SIZE * row


def game_at(mem, row, place):
    """The number of the game at that place of a row."""
    return mem.uint(row_address(row) + ROW_GAMES + 2 * place, 2)


def row_name(mem, row):
    """The name of a row: its land, gate, tower or shop shelf."""
    return places.words_at(mem, row_address(row) + ROW_NAME)


def title(mem, number):
    """The name of a rhythm game, or of a gate's game, by its number in a row."""
    if number in GATE_ROWS:
        return places.words_at(mem, V.GATE_GAMES + 4 * GATE_ROWS[number])
    if number < medals.GAMES:
        return places.words_at(mem, V.GAME_TABLE + places.GAME_SIZE * number + places.GAME_NAME)
    return ""


def game_is_open(mem):
    """Is the page of one of the museum's games open, or on its way?"""
    here = scene.current(mem, V.MUSEUM_SCENE)
    step = mem.u8(here + STEP) if here is not None else CHOOSING
    return step > CHOOSING and step not in LEAVING


def entering_museum(mem):
    here = scene.current(mem, V.MUSEUM_SCENE)
    return here is not None and mem.u8(here + STEP) == ENTERING


def museum(mem):
    """The Exhibit the cursor is on, None while not choosing. Coming to a
    shorter row, the game itself puts the place right only after the slide."""
    here = scene.current(mem, V.MUSEUM_SCENE)
    if here is None or mem.u8(here + STEP) != CHOOSING:
        return None
    row = mem.u32(here + ROW)
    if row >= ROWS:
        return None
    count = mem.u32(row_address(row))
    place = min(mem.u32(here + PLACE), count - 1)
    return Exhibit(row, place, count, game_at(mem, row, place))


def exhibit_name(mem, exhibit):
    """Its name, or the game's "???" while it hasn't been played (0024DF8C)."""
    number, row = exhibit.number, row_address(exhibit.row)
    if number in GATE_ROWS:
        shows = places.land_state(mem, mem.u32(row + ROW_WORLD), mem.u32(row + ROW_LAND)) >= GATE_OPEN
    else:
        shows = (medals.state(mem, number) or 0) >= PLAYED
    return title(mem, number) if shows else game_text(mem, COFFEE, "museum_question_name")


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
