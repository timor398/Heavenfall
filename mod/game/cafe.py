"""The Café: the counter the player is at, its words, and what the numbers
there count. No speech here. docs/memory-map.md, "The words of the other
menus" and "The Café's counters"."""

from collections import namedtuple

import system
from game import animations, cursor, medals, scene, talk

KIND = system.VERSION.CAFE_SCENE
DARTS, GOAT, BARISTA, SHOP, MUSEUM = range(5)       # the counters, from the left

# In the scene (its update, 001929EC): the step, how long until a talk opens,
# polls since it came in; it takes no press before the sixth.
STEP, CHOOSING, OPENING, SINCE, FIRST = 0xDC, 0xD, 0xEC, 0xE4, 6
ENTERING = {0, 0x28}                    # the steps before CHOOSING: from outside, from the shop
BAR = 0xA4                              # the screen with the bar; while one of these
TO_THE_BARISTA = range(0x12, 0x16)      # animations is on, before and after a talk, it takes no press
WHO, CUSTOMERS = 0x111, 7               # who is at the bar: below this a customer, else the barista
# In the file played, a byte each: is the counter there yet; turnips to pick.
IS_OPEN = {DARTS: 0x2D99, GOAT: 0x2D95, SHOP: 0x2D96}
TURNIPS = 0x3011

Counter = namedtuple("Counter", "number half label")    # half: 0 left, 1 right

# The text boxes with a number after a picture -> what the player has that
# many of (set by 00335760, 00244928), and which show at which counter.
COUNTERS = {"info_coinT_00": "coins", "info_coinT_01": "flow_balls", "info_coinT_02": "coins",
            "info_goatT_01": "turnips", "info_goatT_02": "silver_turnips", "info_goatT_03": "gold_turnips"}
SHOWN_AT = {GOAT: ("info_goatT_00", "info_goatT_01", "info_goatT_02", "info_goatT_03", "info_coinT_00"),
            SHOP: ("info_coinT_01", "info_coinT_02")}
TURNIP_BOXES = {"info_goatT_01", "info_goatT_02", "info_goatT_03"}
LEFT_TO_COUNT = 0x12C                   # in the scene: picked turnips still being added one by one
NOT_OPEN = "coffee_caption_not_open"


def picking(mem):
    """Is the game still counting up the turnips just picked?"""
    here = scene.current(mem, KIND)
    return here is not None and mem.u32(here + LEFT_TO_COUNT) != 0


def caption(mem, here, played, number, half):
    """The label of a counter's name (00243254)."""
    if number in IS_OPEN and not mem.u8(played + IS_OPEN[number]):
        return NOT_OPEN
    if number == DARTS:
        return "coffee_caption_darts"
    if number == GOAT and half:
        return "coffee_caption_goat_food_" + ("a" if mem.u8(played + TURNIPS) else "b")
    if number == GOAT:
        return "coffee_caption_goat"
    if number == BARISTA:
        return "coffee_caption_" + ("naviChar" if mem.u8(here + WHO) < CUSTOMERS else "master")
    if number == SHOP:
        return "coffee_caption_shop"
    return "coffee_caption_museum_" + ("front" if half else "entrance")


def at_a_talk(mem, here):
    """Is a talk about to open by itself, or just over? The first visit begins with one."""
    if mem.u32(here + OPENING) or talk.is_open(mem):
        return True
    bar = mem.pointer(here + BAR)       # none while the Café is being built
    return bar is not None and any(animations.is_on(mem, bar, number) for number in TO_THE_BARISTA)


def entering(mem):
    """Is the player still walking in, or held up by a talk?"""
    here = scene.current(mem, KIND)
    return here is not None and (mem.u8(here + STEP) in ENTERING or mem.u32(here + SINCE) < FIRST
                                 or at_a_talk(mem, here))


def counter(mem):
    """The Counter the player is at, None while they can't move."""
    here, played = scene.current(mem, KIND), medals.file(mem)
    if (here is None or played is None or mem.u8(here + STEP) != CHOOSING
            or mem.u32(here + SINCE) < FIRST or at_a_talk(mem, here)):
        return None
    number, half = cursor.cafe_place(mem, here)
    if number > MUSEUM:
        return None
    return Counter(number, half, caption(mem, here, played, number, half))
