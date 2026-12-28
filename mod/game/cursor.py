"""Where the player is in the game's menus: which place, of how many. No
speech here. From each menu's own code (docs/memory-map.md, "Where the cursor
is"): the numbers its up, down, left and right change, and the ones they stop
at. A menu that isn't here has no position known, and none is said.

Each function gets the scene object (here) and returns (place from 1, how
many) or None. The offsets above it are in that object, unless they say
otherwise."""

import system
from game import medals, scene, shop

V = system.VERSION
# The boxes with the name of the chosen thing in these menus (the badges and
# the memories have only its description). The position is said after them.
NAMES = ("titleT_game1", "titleT_game2", "titleT_gateU", "titleT", "nameT", "badgeT", "movieT")


def position(mem):
    """(place from 1, how many), or None in a menu we don't know that of."""
    here = mem.follow(scene.CURRENT, scene.OBJECT, 0)
    read = MENUS.get(mem.u32(here)) if here else None
    return checked(read(mem, here)) if read else None


def checked(found):
    return found if found and 1 <= found[0] <= found[1] else None


ROWS = 0x1E8                                                # pointer to the rows
ROW_LIST, ROW_COUNT, ROW_CHOSEN = 0x204, 0x218, 0x21C       # in the rows
ROW_KIND, ROW_ORDER, PLACE_COUNT, PLACE_CHOSEN = 0xC, 0x11C, 0x124, 0x128   # in one row
WITH_ORDER = 1      # the kind of row whose places have an order of their own


def game_list(mem, here):
    """The place in its row: a land's games, a gate's, or the row at the top,
    which has its order in a list of its own (00166B60, 001679A4, 00253C50)."""
    rows = mem.pointer(here + ROWS)
    if rows is None or mem.u32(rows + ROW_CHOSEN) >= mem.u32(rows + ROW_COUNT):
        return None
    row = mem.pointer(mem.u32(rows + ROW_LIST) + 4 * mem.u32(rows + ROW_CHOSEN))
    if row is None:
        return None
    count, at = mem.u32(row + PLACE_COUNT), mem.u32(row + PLACE_CHOSEN)
    if mem.u8(row + ROW_KIND) == WITH_ORDER:
        order = mem.pointer(row + ROW_ORDER)
        places = [mem.u32(order + 4 * n) for n in range(min(count, medals.GAMES))] if order else []
        if at not in places:
            return None
        at = places.index(at)
    return at + 1, count


def tower(mem, here):
    """The floor, from the bottom (002590E0)."""
    return mem.u32(here + medals.TOWER_AT) + 1, medals.TOWER_GAME_COUNT


COUNTER, HALF = 0xD4, 0xD8
LAST_IS_OPEN = 0x2D98       # in the file played: is the last place there (0038B8A0)


def cafe(mem, here):
    """Its places from left to right: a counter, and at two of them a left
    and a right half (001929EC)."""
    places = [(0, 0), (1, 0), (1, 1), (2, 0), (3, 0), (4, 0)]
    save = mem.pointer(medals.SAVE)
    if save is None:
        return None
    if mem.u8(save + mem.u32(save + medals.FILE) * medals.FILE_SIZE + LAST_IS_OPEN):
        places.append((4, 1))
    at = mem.u8(here + COUNTER), mem.u32(here + HALF)
    return (places.index(at) + 1, len(places)) if at in places else None


def shop_menu(mem, here):
    """What to buy: items, music or games. The shelves are in shop.py."""
    if mem.u8(here + shop.STEP) != shop.CHOOSING:
        return None
    return mem.u32(here + shop.CATEGORY) + 1, len(shop.CATEGORIES)


MUSEUM_STEP, MUSEUM_ROW, MUSEUM_PLACE = 0xAC, 0xB0, 0xBC
CHOOSING_UP_TO = 1                      # the steps after it: a game is open
MUSEUM_ROW_COUNT, MUSEUM_ROW_SIZE = 0x1D, 0x1C


def museum(mem, here):
    """The place in its row; a table has how many each row holds (00198094)."""
    row = mem.u32(here + MUSEUM_ROW)
    if mem.u8(here + MUSEUM_STEP) > CHOOSING_UP_TO or row >= MUSEUM_ROW_COUNT:
        return None
    return mem.u32(here + MUSEUM_PLACE) + 1, mem.u32(V.MUSEUM_ROWS + MUSEUM_ROW_SIZE * row)


def grid(size, column, row):
    """A menu of rows and columns, counted along each row. size: where the
    game has how many columns, then how many rows. column, row: where the
    cursor is, in the scene."""
    def read(mem, here):
        columns, rows = mem.u32(size), mem.u32(size + 4)
        return mem.u32(here + row) * columns + mem.u32(here + column) + 1, columns * rows
    return read


badges = grid(V.BADGE_GRID, 0x104, 0x108)       # 001811D4
mascots = grid(V.MASCOT_GRID, 0x100, 0x104)     # 0019692C

MEMORY, MEMORIES = 0xB0, 3


def memories(mem, here):
    """The three films (001829C4)."""
    return mem.u32(here + MEMORY) + 1, MEMORIES


LAND_STEP, AT_CAMPAIGN = 0xF4, 0xF7
AT_ENTRANCE = 3     # the step


def challenge_land(mem, here):
    """At the entrance: the Perfect Campaign left, the challenges right (001D3B64)."""
    if mem.u8(here + LAND_STEP) != AT_ENTRANCE:
        return None
    return (1 if mem.u8(here + AT_CAMPAIGN) else 2), 2


MENUS = {V.LIST_SCENE: game_list, V.TOWER_SCENE: tower, V.CAFE_SCENE: cafe, V.SHOP_SCENE: shop_menu,
         V.MUSEUM_SCENE: museum, V.BADGE_SCENE: badges, V.MASCOT_SCENE: mascots,
         V.MEMORIES_SCENE: memories, V.CHALLENGE_SCENE: challenge_land}


WHEEL = 0x310                                       # pointer to the wheel of challenges
WHEEL_PLACES, WHEEL_WORLD, WHEEL_OPEN = 0x14, 0x24, 0x26    # in the wheel: the place in each world,
                                                    # the world, a byte per challenge: is it open
WORLDS, WORLD_SIZE = 3, 0x28
WORLD_COUNTS, WORLD_LISTS = 0x7B28, 0x7B34          # at CHALLENGE_LISTS: how many, their numbers


def challenge(mem):
    """The same for the wheel of challenges (003634E8, 00204874): the place in
    its world, of the challenges the wheel stops at. The game keeps each
    world's challenges as a list of numbers, and the wheel passes by those
    that aren't open yet."""
    here = scene.current(mem, V.CHALLENGE_SCENE)
    wheel = mem.pointer(here + WHEEL) if here else None
    lists = mem.pointer(V.CHALLENGE_LISTS)
    if wheel is None or lists is None:
        return None
    world = mem.u8(wheel + WHEEL_WORLD)
    if world >= WORLDS:
        return None
    count = mem.u8(lists + WORLD_COUNTS + 4 * world)
    numbers = mem.bytes(lists + WORLD_LISTS + WORLD_SIZE * world, WORLD_SIZE)[:count]
    is_open = [bool(mem.u8(wheel + WHEEL_OPEN + number)) for number in numbers]
    at = mem.u32(wheel + WHEEL_PLACES + 4 * world)
    if at >= len(is_open) or not is_open[at]:
        return None
    return checked((sum(is_open[:at + 1]), sum(is_open)))
