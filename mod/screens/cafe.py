"""The Café. Says the counter, its place, and what the player has that counts
there: "Shop, 5 of 7, you have 3 Flow Balls, 522 coins". On the screen a
picture says what the numbers are."""

from game import cafe, cursor, layers
from game.language import game_text
from screens.menu import Menu, Rest
from strings import amount, local, or_locked


class CafeRest(Rest):
    """Says a number only when it changes while the player is at its counter,
    as turnips are picked, and then once it is counted up."""

    def dress(self, mem, now, ctx):
        hidden = {name for names in cafe.SHOWN_AT.values() for name in names if name not in self.told}
        if cafe.picking(mem):
            hidden |= cafe.TURNIP_BOXES
        return {key: amount(mem, cafe.COUNTERS[key[1]], words) if key[1] in cafe.COUNTERS else words
                for key, words in now.items() if key[1] not in hidden}


class Cafe(Menu):
    name = "Café"
    KIND = cafe.KIND
    BOXES = ("titleT_game1",)
    REST = CafeRest

    def arriving(self, mem):
        return cafe.entering(mem)

    def at(self, mem):
        return cafe.counter(mem)

    def parts(self, mem, ctx, at):
        name, position = or_locked(mem, game_text(mem, "coffee.msbt", at.label)), cursor.position(mem)
        if self.last and self.last[:2] == at[:2]:
            return [name]       # the same counter: the last turnips are picked
        return [name] + (ctx.position(*position) if position else []) + self.counts(mem, at)

    def counts(self, mem, at):
        """The numbers of this counter, "you have" before the first amount."""
        if at.label == cafe.NOT_OPEN:
            return []
        out, first = [], True
        for box, words in layers.box_words(mem, cafe.SHOWN_AT.get(at.number, ())).items():
            if box in cafe.COUNTERS:
                words = amount(mem, cafe.COUNTERS[box], words)
            self.rest.told[box] = words
            if box in cafe.COUNTERS and first:
                words, first = local(mem, "you_have").format(what=words), False
            out.append(words)
        return out
