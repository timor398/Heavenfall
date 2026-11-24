"""The mod's own words (data/words.tsv): only what the game has no text for.
A name with a line per language (coins_EN, coins_FR, ...) is said in the
language the game runs in, English if that has no line."""

import paths
from game.language import LANGUAGE
from retroaccess.words import Words

WORDS = Words(paths.WORDS)
FALLBACK = "EN"


def local(mem, name):
    language = LANGUAGE.now(mem) or FALLBACK
    return WORDS.get("%s_%s" % (name, language)) or WORDS["%s_%s" % (name, FALLBACK)]
