"""The museum: rows of games, a row for each land, gate, tower and shop shelf.
Says the row when that changed, the name, the result and the Skill Star (both
pictures there), then the place in its row. The page
of an opened game is a row of choices (its paper, its music, the epilogue, Play
Game): opening it says the result once, then the choice the cursor is on. The
epilogue has a card for each result: says which, and its caption."""

import system
from game import collection, layers, places
from game.language import game_text
from screens.menu import Menu, Rest
from screens.parts import part, won
from settings import DESCRIPTION, FLOW, HIGH_SCORE, STAR
from words import local, or_locked


class MuseumRest(Rest):
    PARTS = {"norikanT_00": FLOW, "norikanT_01": FLOW, "commonT": DESCRIPTION}   # "Your Flow", the number


class Museum(Menu):
    name = "museum"
    KIND = system.VERSION.MUSEUM_SCENE
    REST = MuseumRest
    NAME, ROW = "titleT_game1", "land_nameT"
    STAR_BOX, SCORE, GATE_SCORE, GATE_NUMBER = "starT", "numberT", "gate_scoreT", "gate_numberT"
    ABOUT = ("commonT", "practiceT")        # beside Play Game: the description, "No practice"
    TITLE = "titleT"        # on the page the game's name again, on an opened paper that one's own
    BOXES = (NAME, ROW, TITLE, "scoreT", STAR_BOX, SCORE, GATE_SCORE, GATE_NUMBER) + tuple(
        box for box, _rating in collection.CARDS)

    def at(self, mem):
        """In the rows, or on a page once the sign with the choice's name is up."""
        choice = collection.choice(mem)
        if choice is None:
            return collection.museum(mem) or collection.card(mem)
        return choice if self.NAME in self.shown(mem) else None

    def shown(self, mem):
        """{box: words} of what shows now."""
        return {box: words for (_screen, box), words in self.rest.texts.read(mem).items()}

    def arriving(self, mem):
        return collection.entering_museum(mem)

    def follow(self, mem, ctx):
        """What a choice opens is read as it shows; back from it the choice is
        said again."""
        opened = collection.is_opened(mem)
        self.rest.without = frozenset(self.BOXES) - ({self.TITLE} if opened else set())
        if opened and isinstance(self.last, collection.Choice):
            self.last = self.last._replace(at=None)
        elif isinstance(self.last, collection.Card) and not opened:
            self.last = self.last._replace(card=None)
        super().follow(mem, ctx)

    def parts(self, mem, ctx, at):
        if isinstance(at, collection.Exhibit):
            medal = [] if at.number in collection.GATE_ROWS else won(mem, at.number)
            return [or_locked(mem, collection.exhibit_name(mem, at))] + medal + ctx.position(at.place + 1, at.count)
        if isinstance(at, collection.Card):
            box, rating = collection.CARDS[at.card]
            caption = layers.box_words(mem, (box,)).get(box)    # also while the card still slides in
            return [local(mem, rating), caption] + ctx.position(at.card + 1, at.count)
        shown = self.shown(mem)
        opened = [] if isinstance(self.last, (collection.Choice, collection.Card)) else self.result(mem, shown)
        about = {box: shown[box] for box in self.ABOUT if box in shown}     # only beside Play Game
        self.rest.told.update(about)
        return opened + self.choice_words(mem, at, shown[self.NAME]) + ctx.position(at.at + 1, at.count) + [
            part(MuseumRest.PARTS[box], words) if box in MuseumRest.PARTS else words for box, words in about.items()]

    def choice_words(self, mem, at, words):
        """The name of a choice; for "???" what it is, and that it is locked."""
        said = or_locked(mem, words)
        return [words] if said == words else [collection.kind_name(mem, at), said]

    def result(self, mem, shown):
        """The best score and the Skill Star, those that the page shows."""
        if self.GATE_NUMBER in shown:
            return [part(HIGH_SCORE, shown.get(self.GATE_SCORE)), part(HIGH_SCORE, shown[self.GATE_NUMBER])]
        if self.SCORE not in shown:
            return []
        score = game_text(mem, places.MAP, "map_best_score", {places.SCORE: shown[self.SCORE]})
        return [part(HIGH_SCORE, score), part(STAR, shown.get(self.STAR_BOX))]

    def row(self, at):
        return at.row

    def row_words(self, mem, ctx, at):
        return [collection.row_name(mem, at.row)]
