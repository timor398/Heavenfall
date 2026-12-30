"""The mod's own words (data/strings): only what the game has no text for.
Said in the language the game runs in. Until that is known it is the language
of Windows, English if there is no file for it."""

import paths
from game.language import LANGUAGE, game_text
from verticalblank.strings import Strings

# The game's name for a language -> its folder in data/strings
FILES = {"EN": "en", "FR": "fr", "GE": "de", "IT": "it", "SP": "es"}


class LanguageStrings(Strings):
    def sign(self, name):
        """The words for a picture in the game's text, "" if it has none: a
        wrong name is worse. Asking makes the runner log the missing name."""
        words = self[name]
        return "" if words == name else words


STRINGS = LanguageStrings(paths.STRINGS, lambda: FILES.get(LANGUAGE.last))


def local(mem, name):
    """A line, after a look at which language the game runs in now."""
    LANGUAGE.now(mem)
    return STRINGS[name]


def sentences(parts):
    """Whole sentences as one text, for a description. A line's parts are
    joined with commas instead (joined, in the kit)."""
    return " ".join(part for part in parts if part)


def or_locked(mem, words):
    """Our "locked" for the game's "???", which it writes for all the player
    doesn't have yet; other words as they are."""
    return local(mem, "locked") if words == game_text(mem, "coffee.msbt", "museum_question_name") else words


COUNTED = ("coins", "flow_balls", "turnips", "silver_turnips", "gold_turnips")


def amount(mem, counted, number):
    """A number the game shows ("5", "×3") with what it counts, one of
    COUNTED; words that are no number as they are."""
    digits = number.lstrip("×")
    if not digits.isdigit():
        return number
    return local(mem, counted + "_one" if digits == "1" else counted).format(number=digits)
