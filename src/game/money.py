"""The coins and the Flow Balls on screen. When they change, the game counts
them up or down there one by one. No speech here."""

import system
from game import layers

KIND = system.VERSION.MONEY         # the screen that shows both
LEFT = {"moneyT": 0x54, "noriT": 0x64}      # box -> where its screen keeps how many are still to be counted
FALLING = system.VERSION.FALLING_COINS      # after a game: the screen where the coins it gave fall
COINS, COIN = 0x160, 0x98           # in it: how many, and their panes. One that lands is hidden and counted


def counting(mem, screen, box):
    """Is the number in this box still on its way to the real one?"""
    if box not in LEFT or mem.u32(screen) != KIND:
        return False
    return mem.u32(screen + LEFT[box]) != 0 or (box == "moneyT" and landing(mem))


def landing(mem):
    """Did some of the coins a game gave land, and are others still to come?
    Before the first one the number is still the old one, and stays."""
    for screen in layers.screens(mem):
        if mem.u32(screen) == FALLING:
            coins = [mem.u32(screen + COIN + 4 * i) for i in range(mem.u32(screen + COINS))]
            return len({mem.u8(coin + layers.FLAGS) & 1 for coin in coins}) == 2
    return False
