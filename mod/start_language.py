"""The language for what the mod says before it knows the game's: that of
Windows, which is mostly the screen reader's too. Needs no game."""

import ctypes

# The language part of a Windows language number -> the game's name for it
GAMES = {0x0C: "FR", 0x07: "GE", 0x10: "IT", 0x0A: "SP"}


def game_language(number):
    """English for a language the game doesn't have."""
    return GAMES.get(number & 0x3FF, "EN")


START = game_language(ctypes.WinDLL("kernel32").GetUserDefaultUILanguage())
