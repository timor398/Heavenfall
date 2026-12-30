"""The shop: the choice of what to buy, and the shelves. Says the shelf when
that changed, the name, the price ("5 Flow Balls"), the place on the shelf and
the description. What the player has comes after it, when it appears or
changes. On the screen a picture or the place says what the numbers are."""

from game import shop
from screens.menu import Menu, Rest
from screens.parts import part
from settings import DESCRIPTION
from strings import amount, local, or_locked


class ShopRest(Rest):
    at_shelves = False

    def dress(self, mem, now, ctx):
        """At the shelves the money gets a name of its own: elsewhere the
        coins are only said when they change. The signs over sold things are
        left out: the thing itself is said as sold out."""
        now = {key: words for key, words in now.items() if not key[1].startswith(shop.SOLD_SIGN)}
        goods = shop.at(mem)
        if goods:       # else on the way, or buying: as it was
            self.at_shelves = goods.thing is not None
        if not self.at_shelves:
            return now
        return {(key[0], "shop " + key[1]) if key[1] in shop.MONEY else key:
                local(mem, "you_have").format(what=amount(mem, shop.MONEY[key[1]], words))
                if key[1] in shop.MONEY else words for key, words in now.items()}


class Shop(Menu):
    name = "shop"
    KIND = shop.KIND
    BOXES = ("titleT_game1", "titleT_gateU", "titleT_gateU2", "titleT_gateL", "titleT_gateL2", "itemT", "coutT")
    REST = ShopRest

    def arriving(self, mem):
        return shop.entering(mem)

    def at(self, mem):
        return shop.at(mem)

    def parts(self, mem, ctx, at):
        words = shop.words(mem, at)
        if words is None:
            return []
        name, price, about = words
        about = part(DESCRIPTION, about)
        if at.thing is None:
            return [name] + ctx.position(at.category + 1, len(shop.CATEGORIES)) + [about]
        cost = "" if price is None else amount(mem, shop.CATEGORIES[at.category].money, str(price))
        return [or_locked(mem, name), cost] + ctx.position(at.place + 1, at.count) + [about]

    def row(self, at):
        return None if at.thing is None else (at.category, at.shelf)

    def row_words(self, mem, ctx, at):
        if at.category == shop.GAMES:
            return ctx.position(*shop.shelf_place(at), local(mem, "shelf"))
        return [shop.shelf_name(mem, at)]
