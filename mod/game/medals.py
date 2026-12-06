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
# A tower (seen live in Lush Tower, 2026-11-28; the code: 0016311C): the
# scene's +A5 on, one byte per floor, the games' numbers (Lush: 0F Spaceball,
# 25 Dog Ninja, 34 Hole in One, 4A Sumo Brothers, 5E Lush Remix); +F8 the
# floor it stands on (0 at the start; 2 to 3 as it moved on from Hole in One).
TOWER_GAMES, TOWER_AT, FLOORS = 0xA5, 0xF8, 6
# +A4 the tower's number (8 Lush Tower, 4 Barbershop Tower, 1 and 2 seen;
# recordings 2026-11-28 back to the tower, 2026-12-06 remix clear and tower
# talk). Each tower's progress in the save file: one byte per tower from
# +2C74 (the code: 002538E4 reads it, 0022CB74 writes it): 1 or 2 while its
# flow isn't fixed, 3 once it is. The map (001F2E44) starts a tower's ending
# talk ("You've fixed Barbershop Tower's flow!") once all its five games are
# OK or better (state 4 on) while its byte is 1 or 2, then sets it to 3.
TOWER_NUMBER, TOWER_PROGRESS, TOWER_DONE, TOWER_GAME_COUNT, CLEARED = 0xA4, 0x2C74, 3, 5, 4


def tower_ending_coming(mem):
    """In a tower whose ending talk the game is about to start: all its games
    beaten just now, its flow not fixed yet (it shows the last game's page for
    a second, then leaves for the talk)."""
    here = scene.current(mem, TOWER)
    save = mem.pointer(SAVE)
    if here is None or not save:
        return False
    played = mem.u32(save + FILE)
    if played > 3:
        return False
    tower = mem.u8(here + TOWER_NUMBER)
    progress = mem.u8(save + played * FILE_SIZE + TOWER_PROGRESS + tower)
    if progress not in (1, 2):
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
