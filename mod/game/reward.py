"""What a StreetPass duel gave: each number is beside a picture of what it
counts (docs/memory-map.md, "StreetPass reward"). No speech here."""

import system
from game import animations

KIND = system.VERSION.REWARD
PICTURE = {"T_value00": 1, "T_value01": 2}      # the number's box -> the animation of its picture
WHAT = ("coins", "turnips", "gold_turnips", "silver_turnips")   # by the picture's frame (001743C0)


def counted(mem, screen, box):
    """What the number in this box counts, one of WHAT; None for another box
    or screen."""
    if box not in PICTURE or mem.u32(screen) != KIND:
        return None
    frame = animations.frame(mem, screen, PICTURE[box])
    return None if frame is None else WHAT[int(frame)]
