"""The shop. The general reader, with the bare numbers of the shelves put in
words: the price ("5 Flow Balls"), the shelf ("shelf 1 of 6") and what the
player has. On the screen a picture or the place says what they are.

- The name, the price, the place on the shelf and the description come first,
  then the shelf and the money, each only when it changes. The place and the
  shelf follow the positions setting.
- The shelf waits for the name: while the shelves slide the game shows its
  number and hides the name.
- Each thing on the shelves is said on every move, also when it has the same
  words as the one before (two that are "???")."""

import re

from game import scene, shop
from screens.everything import Everything
from words import amount, local


PLACE = "position"      # ours, in no box: the place on the shelf
THING = shop.NAMES | shop.PRICES | {PLACE, shop.ABOUT}      # what belongs to the chosen thing


def order(name):
    """Lower is said first; the same number keeps the order on the screen."""
    if name in shop.NAMES or name in shop.PRICES:
        return 0
    if name == PLACE:
        return 1
    return 3 if name == shop.SHELF or name in shop.MONEY else 2


def in_words(mem, ctx, money, name, words):
    """A box's words, its bare number put in words. money: what counts here."""
    if name in shop.PRICES:
        return amount(mem, money, words)
    if name in shop.MONEY:
        return local(mem, "you_have").format(amount(mem, money, words))
    if name == shop.SHELF:
        numbers = re.fullmatch(r"(\d+) / (\d+)", words)
        if numbers:     # else as the game has it
            return "".join(ctx.position(*numbers.groups(), local(mem, "shelf")))
    return words


class Shop(Everything):
    name = "shop"

    def detect(self, mem):
        return scene.current(mem, shop.KIND) is not None

    def dress(self, mem, now, ctx):
        here = shop.shelf(mem)
        if here is None:
            return now
        money, page, at, count = here
        if any(key[1] in shop.NAMES for key in now):
            now = {**now, ("shop", PLACE): "".join(ctx.position(at + 1, count))}
        else:       # the shelves slide
            now = {key: words for key, words in now.items() if key[1] != shop.SHELF}
        out = {}
        for key in sorted(now, key=lambda key: order(key[1])):
            words = in_words(mem, ctx, money, key[1], now[key])
            if key[1] in THING:
                key += page, at
            elif key[1] in shop.MONEY:
                # a name of its own: on other screens the coins are only said when they change
                key = key[0], "shop money"
            if words:       # empty: a position, with positions off
                out[key] = words
        return out
