"""The places on the game list and in a tower: which one the cursor is on, and
the game's own words for it. No speech here. docs/memory-map.md, "The words of
the game list".

The cursor changes at the press, before the screen slides. So the words are
looked up by the place's number in the game's own tables, as its own code
does (00229E94, 00258EF4), and not read from the screen."""

from collections import namedtuple

import system
from game import cursor, medals, scene
from game.language import game_text

V = system.VERSION
# kind: one of the four below. number: of that game, gate or tower, or the
# world the way starts from. land: (world, row), None at a sign and in a tower.
# opened: False hides all but the name.
Place = namedtuple("Place", "kind number land opened")
GAME, TOWER, GATE, WAY = 0, 1, 2, "way"     # the numbers are the game's own (in a place)

WORLD = 0x1F4                               # in the list's scene: 0 earth, 1 heaven
STEP = 0x22C                                # in the rows: what the list is doing
ON_A_PLACE = {1, 2, 3, 4, 5, 10}            # in hand, another land, another place, back from the way
ON_THE_WAY = {8, 9}                         # to the sign to the other world, and at it
PLACES, KIND, NUMBER = 0x114, 0x108, 0x10C  # in a row; in a place
SAVED_WORLD, SAVED_ROW = 0x12C, 0x130       # in a row: where its state is in the save data
LAND_STATES, LANDS_IN_WORLD, OPENED = 0x2C34, 0x10, 4   # in a file: a byte per land; open from here on


def land_state(mem, world, row):
    """How far the player is with a land, in the file being played (00261914)."""
    return mem.u8(medals.file(mem) + LAND_STATES + LANDS_IN_WORLD * world + row)


def on_list(mem):
    """The Place the game list's cursor is on, None while it isn't in the
    player's hands."""
    here = scene.current(mem, V.LIST_SCENE)
    rows = mem.pointer(here + cursor.ROWS) if here and scene.ready(mem) else None
    row = cursor.row(mem, rows) if rows else None
    if row is None:
        return None
    step, land = mem.u8(rows + STEP), (mem.u32(here + WORLD), mem.u32(rows + cursor.ROW_CHOSEN))
    if step in ON_THE_WAY:
        return Place(WAY, land[0], None, True)
    at = mem.u32(row + cursor.PLACE_CHOSEN)
    if step not in ON_A_PLACE or at >= mem.u32(row + cursor.PLACE_COUNT):
        return None
    place = mem.pointer(mem.u32(row + PLACES) + 4 * at)
    if place is None or medals.file(mem) is None:
        return None
    state = land_state(mem, mem.u32(row + SAVED_WORLD), mem.u32(row + SAVED_ROW))
    return Place(mem.u8(place + KIND), mem.u32(place + NUMBER) & 0xFF, land, state >= OPENED)


def in_tower(mem):
    """The Place a tower's cursor is on, None while it isn't in the player's
    hands."""
    here = scene.current(mem, V.TOWER_SCENE)
    if here is None or not scene.ready(mem) or medals.tower_ending_coming(mem):
        return None
    floor = mem.u32(here + medals.TOWER_AT)
    if floor >= medals.TOWER_GAME_COUNT:
        return None
    return Place(GAME, mem.u8(here + medals.TOWER_GAMES + floor), None, True)


# Parts of the game's texts
INFO, MAP, LAYOUT, COFFEE = "game_info.msbt", "map.msbt", "layout.msbt", "coffee.msbt"
GAME_SIZE, GAME_NAME, GAME_ABOUT, GAME_PRACTICE = 0x34, 0x14, 0x18, 0x32    # a game in GAME_TABLE
GATE_SIZE, GATE_NAME, GATE_ABOUT, GATE_LEVEL, GATE_COST = 0x24, 0x10, 0x14, 0x18, 0x20  # in GATE_TABLE
GATES_OF_A_GAME, GATES = 4, 0x10            # easy, normal, hard, endless
TOWER_SIZE, TOWERS = 0xC, 10
LAND_SIZE, WORLD_SIZE = 0x20, 0x200
GATE_STATES, GATE_CLEARED = 0x2C84, 2       # in a file: a byte per gate; free from here on
# The signs, up from earth and down from heaven: their names (map.msbt) and descriptions
WAY_NAMES = ("map_cursor_to_sky", "map_cursor_to_ground")
WAY_ABOUTS = ("warp_info_gr", "warp_info_sk")
SCORE, COST = (1, 0xE), (1, 0x17)           # the codes in a text that stand for them (0029C4DC)


def label(mem, address):
    """The label that is written there."""
    return mem.bytes(address, 0x30).split(b"\0")[0].decode("ascii")


def label_at(mem, address):
    """The label a table has a pointer to."""
    return label(mem, mem.u32(address))


def words_at(mem, address, part=INFO):
    """The game's words for the label a table has a pointer to."""
    return game_text(mem, part, label_at(mem, address))


def star_words(mem, game):
    """The game's "Skill Star" for a rhythm game whose star is won, else ""."""
    return game_text(mem, LAYOUT, "epilogue_commonD_sub_star_T") if medals.has_star(mem, game) else ""


def game_words(mem, game):
    """{what: words} of a rhythm game: its name, description, high score,
    and that it has no practice."""
    row, score = V.GAME_TABLE + GAME_SIZE * game, medals.score(mem, game)
    out = {"name": words_at(mem, row + GAME_NAME), "about": words_at(mem, row + GAME_ABOUT),
           "score": game_text(mem, MAP, "map_best_score_no_play") if score is None
           else game_text(mem, MAP, "map_best_score", {SCORE: str(score)})}
    if not mem.u8(row + GAME_PRACTICE):
        out["no practice"] = game_text(mem, LAYOUT, "map_gameExplain_roomD_practiceT")
    return out


def gate_words(mem, gate):
    """{what: words} of one trial of a gate: its name, the gate's game, how
    hard it is, what it costs (or that it's free) and its description."""
    row = V.GATE_TABLE + GATE_SIZE * gate
    cleared = mem.u8(medals.file(mem) + GATE_STATES + gate) >= GATE_CLEARED
    return {"name": words_at(mem, row + GATE_NAME),
            "game": words_at(mem, V.GATE_GAMES + 4 * (gate // GATES_OF_A_GAME)),
            "level": words_at(mem, row + GATE_LEVEL),
            "cost": game_text(mem, INFO, "gate_state_clear") if cleared
            else game_text(mem, MAP, "map_gate_money", {COST: str(mem.u32(row + GATE_COST))}),
            "about": words_at(mem, row + GATE_ABOUT)}


def is_locked(mem, place):
    """Does the game refuse to go in here, with its sound? Only a tower can be
    closed while the cursor gets there (0037ABD0, 002538E4)."""
    return place.kind == TOWER and mem.u8(medals.file(mem) + medals.TOWER_PROGRESS + place.number) == 0


def words(mem, place):
    """{what: words} of a Place, empty for a number the game has no words for."""
    if place.kind == WAY and place.number < len(WAY_NAMES):
        return {"name": way_name(mem, place.number),
                "about": game_text(mem, INFO, WAY_ABOUTS[place.number])}
    if place.kind == TOWER and place.number < TOWERS:
        return {"name": words_at(mem, V.TOWER_TABLE + TOWER_SIZE * place.number)}
    if place.kind == GAME and place.number < medals.GAMES:
        found = game_words(mem, place.number)
    elif place.kind == GATE and place.number < GATES:
        found = gate_words(mem, place.number)
    else:
        return {}
    return found if place.opened else {"name": found["name"]}


def way_name(mem, world):
    """The name of the sign to the other world, in this world."""
    return game_text(mem, MAP, WAY_NAMES[world])


def land_name(mem, land):
    """The name of a land on the game list ("Honeybee Land", "The First Gate")."""
    world, row = land
    return words_at(mem, V.LAND_TABLE + WORLD_SIZE * world + LAND_SIZE * row)
