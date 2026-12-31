"""The parts of a menu's line that the player can turn off. Each is one switch
in settings.py, the same in every menu. A screen says what a part is:

    [name, part(RATING, words), part(DESCRIPTION, words)]

and part() alone decides if it is spoken. The order in a line is fixed: the
name, the medal and the star, the place, the rest. What a game just played
gave is no part of a menu, and always said."""

from game import medals, places
from settings import RATING, STAR
from strings import local


def part(kind, words):
    """The words of a part of this kind, "" while the player has it off."""
    return words if kind.value else ""


def off(boxes):
    """The names of the text boxes that are off, from {box name: its kind}."""
    return {box for box, kind in boxes.items() if not kind.value}


def won(mem, game):
    """[the medal, "Skill Star"] of a rhythm game by its number, "" for what
    isn't won."""
    rating = medals.rating(mem, game)
    return [part(RATING, local(mem, rating) if rating else ""), part(STAR, places.star_words(mem, game))]
