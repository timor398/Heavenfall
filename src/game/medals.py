"""A game's result and high score in the save data (docs/memory-map.md,
"Results per game"). The result is a picture on the game's icon (0024D6EC): it
has no words, so it gets ours. And the towers themselves ("The map's towers").
No speech here."""

import system
from game import scene

SAVE = system.VERSION.SAVE              # pointer to the save data
FILE, FILE_SIZE = 0x7560, 0x2C9 * 8     # in it: the file played; the size of one file
STATE = 0x1CB4                          # in a file: one byte per game
SCORE, SCORE_SCALE = 0x2234, (0x147B, 19)   # in a file: two bytes per game, below 0 if never played
MARKS, MARKS_SIZE = 0x2434, 0x10        # in a file: eight marks of two bytes per game
STAR_AT = 5                             # in the judges: which of those marks is the star's
FLOW_BALLS = 0x2DC6                     # in a file: how many the player has (two bytes; 00257AFC)
GAMES = 0x68
# The state -> names in data/strings: icon_clear, icon_medal (gold),
# icon_perfect (platinum). No picture for the others: Try Again, not played.
RATINGS = {4: "rating_ok", 5: "rating_superb", 6: "rating_perfect"}


def file(mem):
    """Where the file being played starts in the save data, or None."""
    save = mem.pointer(SAVE)
    played = mem.u32(save + FILE) if save else None
    return None if played is None or played > 3 else save + played * FILE_SIZE



def flow_balls(mem):
    """How many Flow Balls the player has, None while no file is played."""
    played = None if scene.current(mem, system.VERSION.TITLE_SCENE) else file(mem)
    return None if played is None else mem.uint(played + FLOW_BALLS, 2)


def state(mem, game):
    """The game's state byte in the file being played."""
    played = file(mem)
    return mem.u8(played + STATE + game) if played and 0 <= game < GAMES else None


def score(mem, game):
    """The game's high score as the game shows it (0029C4DC scales the saved
    number down by a hundred), None if it has none."""
    played = file(mem)
    saved = mem.uint(played + SCORE + 2 * game, 2) if played and 0 <= game < GAMES else 0xFFFF
    times, down = SCORE_SCALE
    return None if saved >= 0x8000 else saved * times >> down


def has_star(mem, game):
    """Whether the game's Skill Star is won, as the game decides it for the
    star next to the name (00255364)."""
    played, judges = file(mem), mem.pointer(system.VERSION.JUDGES)
    if played is None or judges is None or not 0 <= game < GAMES:
        return False
    mark = mem.uint(played + MARKS + MARKS_SIZE * game + 2 * mem.u8(judges + STAR_AT), 2)
    return mark >= mem.u32(system.VERSION.STAR_MARK)


TOWER = system.VERSION.TOWER_SCENE
# In a tower's scene (0016311C): its number, a byte per floor with the game's
# number, and the floor it stands on.
TOWER_NUMBER, TOWER_GAMES, TOWER_AT = 0xA4, 0xA5, 0xF8
TOWER_GAME_COUNT = 5
# In a file, a byte per tower: 1 or 2 while its flow isn't fixed, then 3 (002538E4).
TOWER_PROGRESS, NOT_FIXED = 0x2C74, (1, 2)
CLEARED = 4         # a game's state from here on: OK or better


def tower_ending_coming(mem):
    """In a tower whose ending talk the game is about to start (001F2E44): all
    its games beaten, its flow not fixed yet. It shows the last game's page
    for a second, then leaves for the talk."""
    here = scene.current(mem, TOWER)
    played = file(mem)
    if here is None or played is None:
        return False
    tower = mem.u8(here + TOWER_NUMBER)
    progress = mem.u8(played + TOWER_PROGRESS + tower)
    if progress not in NOT_FIXED:
        return False
    games = mem.bytes(here + TOWER_GAMES, TOWER_GAME_COUNT)
    return all((state(mem, game) or 0) >= CLEARED for game in games)


def rating(mem, game):
    """The name of our words for the game's result ("rating_superb"), or None
    (Try Again, not played)."""
    return RATINGS.get(state(mem, game))
