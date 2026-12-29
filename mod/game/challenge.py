"""The Challenge Train between two games (the map, and on the lower screen the
page of the next game), the entrance of Challenge Land and its wheel of
challenges. No speech here. docs/memory-map.md, "The Challenge Train between
two games" and "Where the cursor is"."""

from collections import namedtuple

import system
from game import cursor, medals, places, scene
from game.language import game_text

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


# The wheel of challenges, in Challenge Land (its update, 001D3B64): the
# steps while it is up, from coming in (21) to the sign of the chosen challenge
# (2A on) and the start. A move changes the place at once.
WHEEL_COMING, WHEEL_CHOOSING, SIGN, WHEEL_GONE = 0x21, 0x22, 0x2A, 0x33
# The challenges themselves: at CHALLENGE_LISTS, by number, each with the labels
# of its name and description in it (00232F80, 00228658, 00228638)
CHALLENGE_SIZE, NAME, ABOUT, IS_HARD = 0x314, 9, 0x49, 0x89
CLEARED = 0x319F            # in a file: a byte per challenge, 1 once it is cleared (0036B52C)
TREASURE = "treasure.msbt"

Chosen = namedtuple("Chosen", "world number position")


def wheel_step(mem):
    """Challenge Land's step while the wheel or the sign is up, else None."""
    here = scene.current(mem, V.CHALLENGE_SCENE)
    step = mem.u8(here + cursor.LAND_STEP) if here is not None else None
    return step if step is not None and WHEEL_COMING <= step < WHEEL_GONE else None


def chosen(mem):
    """The Chosen challenge on the wheel, None while the player can't choose."""
    position = cursor.challenge(mem) if wheel_step(mem) == WHEEL_CHOOSING else None
    if position is None:
        return None
    wheel = mem.u32(scene.current(mem, V.CHALLENGE_SCENE) + cursor.WHEEL)
    world = mem.u8(wheel + cursor.WHEEL_WORLD)
    place = mem.u32(wheel + cursor.WHEEL_PLACES + 4 * world)
    number = mem.u8(mem.u32(V.CHALLENGE_LISTS) + cursor.WORLD_LISTS + cursor.WORLD_SIZE * world + place)
    return Chosen(world, number, position)


def is_cleared(mem, number):
    """Does the wheel show its picture for a cleared challenge (0024B188)?"""
    return mem.u8(medals.file(mem) + CLEARED + number) == 1


def words(mem, number):
    """(name, "Clear" or "", "Super Hard!" or "", description) of a challenge.
    Clear is a picture there; the word is the one the drum lesson ends with."""
    at = mem.u32(V.CHALLENGE_LISTS) + CHALLENGE_SIZE * number
    cleared = game_text(mem, places.LAYOUT, "tutorial_clear_clearT") if is_cleared(mem, number) else ""
    hard = game_text(mem, places.LAYOUT, "select_world_T_Hard") if mem.u8(at + IS_HARD) else ""
    return (game_text(mem, TREASURE, places.label(mem, at + NAME)), cleared, hard,
            game_text(mem, TREASURE, places.label(mem, at + ABOUT)))


def world_name(mem, world):
    return places.words_at(mem, V.CHALLENGE_WORLDS + 4 * world, TREASURE)


ENTRANCE = ("titleT_game1", "titleT_game2")    # the name of what is chosen there
AT_ENTRANCE = {0, 1, 2, 3, 4, 0x3A}     # Challenge Land's steps there: coming in, choosing, leaving, left


def at_entrance(mem):
    """Is the player at the entrance of Challenge Land, or coming or going?"""
    here = scene.current(mem, V.CHALLENGE_SCENE)
    return here is not None and mem.u8(here + cursor.LAND_STEP) in AT_ENTRANCE
