"""The shop: which shelf the player is at, and what things cost there. No
speech here. docs/memory-map.md, "The shop"."""

import system
from game import scene

KIND = system.VERSION.SHOP_SCENE
STEP, CATEGORY, SHELVES = 0xA4, 0xA8, 0xAC  # in the scene; at SHELVES a pointer per category
# The step while the player is at a category's shelves, and the money that
# counts there (its update, 00164714): items, music, rhythm games.
CATEGORIES = ((5, "coins"), (8, "coins"), (0xB, "flow_balls"))
CHOOSING = 2                                # the step while choosing a category
PAGE, PLACE = 0x18, 0x1C                    # in a category's shelves: which shelf, which thing on it
ON_SHELF, COUNT = 0x20, 0xC                 # the shelf itself, and in it how many things it holds

NAMES = {"titleT_gateU", "titleT_gateU2"}   # the bubble over the chosen thing: its name,
PRICES = {"titleT_gateL", "titleT_gateL2"}  # and its price
ABOUT = "itemT"                             # the sign on the lower screen
SHELF = "coutT"                             # "1 / 6"
MONEY = {"moneyT", "noriT"}                 # what the player has: coins, Flow Balls ("×3")


def shelf(mem):
    """(the money that counts here, which shelf, which thing on it, of how
    many), or None when the player isn't at the shelves."""
    here = scene.current(mem, KIND)
    if here is None:
        return None
    category = mem.u32(here + CATEGORY)
    if category >= len(CATEGORIES) or mem.u8(here + STEP) != CATEGORIES[category][0]:
        return None
    at = mem.pointer(here + SHELVES + 4 * category)
    on = mem.pointer(at + ON_SHELF) if at else None
    if on is None:
        return None
    return CATEGORIES[category][1], mem.u32(at + PAGE), mem.u32(at + PLACE), mem.u32(on + COUNT)
