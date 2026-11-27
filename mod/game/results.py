"""The results after a game: numbers the game draws as pictures, read from
memory (docs/memory-map.md). No speech here."""

import system
from game import layers

GAUGE = system.VERSION.RESULT_GAUGE     # the screen that counts the score up
SHOWN, FINAL = 0xDC, 0xE0               # in it: the number shown, the score (hundredths)


def score(mem):
    """The score as the game shows it ("93"), once it has finished counting
    up; None before, or when no results show."""
    for screen in layers.screens(mem):
        if mem.u32(screen) == GAUGE:
            shown, final = mem.u32(screen + SHOWN), mem.u32(screen + FINAL)
            if final and shown == final:
                return str(final // 100)    # 91.90 shows as 91
    return None
