"""The Challenge Train between two games (the map, and on the lower screen the
page of the next game), and the entrance of Challenge Land. No speech here.
docs/memory-map.md, "The Challenge Train between two games"."""

from collections import namedtuple

import system
from game import cursor, scene

V = system.VERSION
STEP, CHOOSING = 0xA8, 2        # what the train's scene is doing (its update, 00298E4C)
BACK = 0x34C                    # just back from a game: how it went is not handled yet
STOP, NONE = 0x344, 0xFF        # the stop the train is at; none before the first
WHICH = 0x345                   # which game of the stop
GAMES_AT_STOP = 0x108           # in the challenge being played: a byte per stop (00226E80)
# The next game's page: its name (cmn_cursorU), the rest (stageinfoD)
PAGE = ("titleT_game1", "explainT", "ruleT", "aimT", "T_tempo", "practiceT")

Stop = namedtuple("Stop", "number which games")


def stop(mem):
    """The Stop the player is at, None while they can't choose. After a game
    the page still holds the one just played while the train moves on (steps 5,
    6 and 8); the game writes the new page as it goes to step 2."""
    here, played = scene.current(mem, V.CHALLENGE_TRAIN_SCENE), mem.pointer(V.CHALLENGE)
    if here is None or played is None or mem.u32(here + STEP) != CHOOSING or mem.u8(here + BACK):
        return None
    number = mem.u8(here + STOP)
    if number == NONE:
        return None
    return Stop(number, mem.u8(here + WHICH), mem.u8(played + GAMES_AT_STOP + number))


ENTRANCE = ("titleT_game1", "titleT_game2")     # the name of what is chosen there
AT_ENTRANCE = {0, 1, 2, 3, 4, 0x3A}     # Challenge Land's steps there: coming in, choosing, leaving, left


def at_entrance(mem):
    """Is the player at the entrance of Challenge Land, or coming or going?"""
    here = scene.current(mem, V.CHALLENGE_SCENE)
    return here is not None and mem.u8(here + cursor.LAND_STEP) in AT_ENTRANCE
