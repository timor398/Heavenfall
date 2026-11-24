"""The mod's own keys (while RetroArch is in front)."""

from game import layers
from words import local

COINS = "moneyT"


def say_coins(mem, ctx):
    """The coins, if the game is showing them."""
    for (screen, name), words in layers.Texts().read(mem).items():
        if name == COINS:
            said = local(mem, "coins").format(words)
            ctx.log("KEY coins: " + said)
            ctx.say(said)
            return


KEYS = {"c": say_coins}
