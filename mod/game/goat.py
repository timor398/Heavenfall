"""Feeding the goat, a pinball game: what is on the launcher, how much of it is
left and how far the goat is. No speech here. docs/memory-map.md, "Feeding the
goat"."""

import struct
from collections import namedtuple

import system
from game import scene
from game.language import game_text

KIND = system.VERSION.GOAT_SCENE
STEP, PLAYING = 0xFC, 2                 # in the scene (its update, 001B0F88)
FEVER = 0x190                           # 0 outside Turnip Fever and its beginning and end
CHOSEN, LEFT = 0x17C, 0x164             # what is launched, and how many the player has of each
LOADED, IS = 0x14C, 0xC                 # the turnip on the launcher, and which kind it is
LEVEL, GROWTH = 0x1A4, 0x1A0
GAUGE, FULL, TO_COUNT = 8, 0x60, 0x20   # in GROWTH: the gauge (how full, 0 to 1), points still being added
MAX_LEVEL = 1099                        # shown as "MAX" (0024B228)
AMMO = ("turnips", "silver_turnips", "gold_turnips", "coins")
COINS = 3                               # a coin launches a turnip of any kind

# loaded: the kind of turnip a coin gives next, None with the player's own.
# full: percent of the gauge, None while it moves and at the highest level.
Feeding = namedtuple("Feeding", "chosen left loaded level full")


def feeding(mem):
    """The Feeding now, None while the player can't launch or change."""
    here = scene.current(mem, KIND)
    if here is None or mem.u8(here + STEP) != PLAYING or mem.u8(here + FEVER):
        return None
    chosen, level = mem.u8(here + CHOSEN), mem.u32(here + LEVEL)
    if chosen >= len(AMMO):
        return None
    loaded = mem.u32(here + LOADED)     # points back into the scene when nothing is left to launch
    loaded = mem.u8(loaded + IS) if chosen == COINS and loaded != here + LOADED else None
    return Feeding(chosen, mem.u32(here + LEFT + 4 * chosen), loaded, level, full(mem, here, level))


def full(mem, here, level):
    growth = mem.u32(here + GROWTH)
    if level >= MAX_LEVEL or mem.u32(growth + TO_COUNT):
        return None
    return int(struct.unpack("<f", mem.bytes(mem.u32(growth + GAUGE) + FULL, 4))[0] * 100)


def level_words(mem, level):
    """The game's "LV 5", or "MAX"."""
    if level >= MAX_LEVEL:
        return game_text(mem, "coffee.msbt", "coffee_goat_lv_max")
    return game_text(mem, "coffee.msbt", "coffee_goat_lv", {(1, 0x12): str(level)})
