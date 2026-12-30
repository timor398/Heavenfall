"""The coins and the Flow Balls on screen. When they change, the game counts
them up or down there one by one. No speech here."""

import system

KIND = system.VERSION.MONEY         # the screen that shows both
LEFT = {"moneyT": 0x54, "noriT": 0x64}      # box -> where its screen keeps how many are still to be counted


def counting(mem, screen, box):
    """Is the number in this box still on its way to the real one?"""
    return box in LEFT and mem.u32(screen) == KIND and mem.u32(screen + LEFT[box]) != 0
