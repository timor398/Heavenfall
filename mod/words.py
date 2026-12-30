"""The mod's own words (data/words.txt): only what the game has no text for.
A name with a line per language (coins_EN, coins_FR, ...) is said in the
language the game runs in, English if that has no line. Until the game's
language is known, WORDS uses that of Windows."""

import paths
from game.language import LANGUAGE, game_text
from start_language import START
from verticalblank.words import Words

FALLBACK = "EN"


class LanguageWords(Words):
    """WORDS["setting_on"] gives setting_on_FR in a French game, for the kit
    (settings, key help), which asks by the plain name. A name with one line
    for every language works as usual."""

    def __getitem__(self, name):
        for language in (LANGUAGE.last or START, FALLBACK):
            words = self.get("%s_%s" % (name, language))
            if words is not None:
                return words
        return super().__getitem__(name)

    def sign(self, name):
        """The words for a picture in the game's text, "" if it has none: a
        wrong name is worse. Asking makes the runner log the missing name."""
        words = self[name]
        return "" if words == name else words


WORDS = LanguageWords(paths.WORDS)


def local(mem, name):
    language = LANGUAGE.now(mem) or FALLBACK
    return WORDS.get("%s_%s" % (name, language)) or WORDS["%s_%s" % (name, FALLBACK)]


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
    return local(mem, counted + "_one" if digits == "1" else counted).format(digits)
