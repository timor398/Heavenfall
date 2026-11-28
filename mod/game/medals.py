"""A game's result on the game list: the picture on its icon (docs/memory-
map.md, "Results per game"). From the code, 2026-11-28: the icon (0024D6EC)
reads the game's state from the save data and shows "icon_clear" for 4,
the gold frame and "icon_medal" for 5, the platinum frame and
"icon_perfect" for 6; nothing else (Try Again, not played). The Rhythm
Heaven Wiki: gold frame and medal = Superb, platinum and the P medal =
Perfect; so clear = OK. The game has no plain words for them: our words
(data/words.tsv). No speech here."""

import system
from game import layers, scene

SAVE = system.VERSION.SAVE              # pointer to the save data
FILE, FILE_SIZE = 0x7560, 0x2C9 * 8     # in it: the file played; the size of one file
STATE = 0x1CB4                          # in a file: one byte per game
LIST, SELECTED = system.VERSION.LIST_SCENE, 0x70
LIST_SCREEN = system.VERSION.LIST_SCREEN    # its +70 low byte: the selected game
GAMES = 0x68
RATINGS = {4: "rating_ok", 5: "rating_superb", 6: "rating_perfect"}   # names in data/words.tsv


def state(mem, game):
    """The game's state byte in the file being played."""
    save = mem.pointer(SAVE)
    if not save or not 0 <= game < GAMES:
        return None
    played = mem.u32(save + FILE)
    if played > 3:
        return None
    return mem.u8(save + played * FILE_SIZE + STATE + game)


TOWER = system.VERSION.TOWER_SCENE
# A tower (from the code, 001F31E8 and 0022CCDC): the scene's +1E8 holds the
# towers (+204 a list, +21C the one open); a tower's +114 lists its games
# (+124 how many), each game's +10C low byte its number. The scene's +F8 is
# the game the tower stands on (2 to 3 as it moved on, recording
# "2026-11-28 back to the tower"; not yet checked against the games).
TOWERS, TOWER_LIST, TOWER_OPEN = 0x1E8, 0x204, 0x21C
TOWER_GAMES, TOWER_COUNT, GAME_NUMBER, TOWER_AT = 0x114, 0x124, 0x10C, 0xF8
MOST_IN_TOWER = 16


def in_tower(mem):
    """The game the tower stands on, or None."""
    here = scene.current(mem, TOWER)
    towers = here and mem.pointer(here + TOWERS)
    if not towers:
        return None
    slot = mem.follow(towers + TOWER_LIST, 4 * mem.u32(towers + TOWER_OPEN))
    tower = slot and mem.pointer(slot)
    count, at = (mem.u32(tower + TOWER_COUNT), mem.u32(here + TOWER_AT)) if tower else (0, 0)
    if not at < count <= MOST_IN_TOWER:
        return None
    slot = mem.follow(tower + TOWER_GAMES, 4 * at)
    game = slot and mem.pointer(slot)
    return mem.u8(game + GAME_NUMBER) if game else None


def selected(mem):
    """The game selected on the game list or in a tower, or None."""
    if scene.current(mem, LIST) is None:
        return in_tower(mem)
    for screen in layers.screens(mem):
        if mem.u32(screen) == LIST_SCREEN:
            return mem.u8(screen + SELECTED)
    return None


def rating(mem):
    """The name of our words for the selected game's result ("rating_superb"),
    or None (Try Again, not played, no game list)."""
    game = selected(mem)
    return None if game is None else RATINGS.get(state(mem, game))
