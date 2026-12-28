"""A game's result on the game list and in a tower: the picture on its icon
(docs/memory-map.md, "Results per game"), which the game takes from the save
data (0024D6EC). It has no words for them, so they get ours. And the towers
themselves ("The map's towers"). No speech here."""

import system
from game import layers, scene

SAVE = system.VERSION.SAVE              # pointer to the save data
FILE, FILE_SIZE = 0x7560, 0x2C9 * 8     # in it: the file played; the size of one file
STATE = 0x1CB4                          # in a file: one byte per game
LIST, SELECTED = system.VERSION.LIST_SCENE, 0x70
LIST_SCREEN = system.VERSION.LIST_SCREEN    # its +70 low byte: the selected game
GAMES = 0x68
# The state -> names in data/words.tsv: icon_clear, icon_medal (gold),
# icon_perfect (platinum). No picture for the others: Try Again, not played.
RATINGS = {4: "rating_ok", 5: "rating_superb", 6: "rating_perfect"}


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
# In a tower's scene (0016311C): its number, a byte per floor with the game's
# number, and the floor it stands on.
TOWER_NUMBER, TOWER_GAMES, TOWER_AT, FLOORS = 0xA4, 0xA5, 0xF8, 6
TOWER_GAME_COUNT = 5
# In a file, a byte per tower: 1 or 2 while its flow isn't fixed, then 3 (002538E4).
TOWER_PROGRESS, NOT_FIXED = 0x2C74, (1, 2)
CLEARED = 4         # a game's state from here on: OK or better


def tower_ending_coming(mem):
    """In a tower whose ending talk the game is about to start (001F2E44): all
    its games beaten, its flow not fixed yet. It shows the last game's page
    for a second, then leaves for the talk."""
    here = scene.current(mem, TOWER)
    save = mem.pointer(SAVE)
    if here is None or not save:
        return False
    played = mem.u32(save + FILE)
    if played > 3:
        return False
    tower = mem.u8(here + TOWER_NUMBER)
    progress = mem.u8(save + played * FILE_SIZE + TOWER_PROGRESS + tower)
    if progress not in NOT_FIXED:
        return False
    games = mem.bytes(here + TOWER_GAMES, TOWER_GAME_COUNT)
    return all((state(mem, game) or 0) >= CLEARED for game in games)


def in_tower(mem):
    """The game the tower stands on, or None."""
    here = scene.current(mem, TOWER)
    if here is None:
        return None
    at = mem.u32(here + TOWER_AT)
    return mem.u8(here + TOWER_GAMES + at) if at < FLOORS else None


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
