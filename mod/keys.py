"""The mod's own keys (while RetroArch is in front).

C: the coins, where the game shows them.
N, M: the touch buttons of the screen showing (game/touch.py): N steps to
the next and says its name in the game's words, M taps the one N last
said (or says the first, if N wasn't pressed on this screen). The tap says
nothing: the game's own sound and what comes next tell."""

from game import layers, touch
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


class TouchKeys:
    def __init__(self):
        self.chosen = None      # (names on this screen, index) last said

    def step(self, mem, ctx):
        found = touch.buttons(mem)
        if not found:
            ctx.log("KEY touch: no touch button here")
            return
        names = tuple(name for name, _button in found)
        at = 0 if not self.chosen or self.chosen[0] != names else (self.chosen[1] + 1) % len(names)
        self.chosen = (names, at)
        ctx.log("KEY touch %d of %d: %s" % (at + 1, len(names), names[at]))
        ctx.say(names[at])

    def tap(self, mem, ctx):
        found = touch.buttons(mem)
        names = tuple(name for name, _button in found)
        if not found or not self.chosen or self.chosen[0] != names:
            self.step(mem, ctx)         # nothing chosen on this screen yet: say the first
            return
        name, button = found[self.chosen[1]]
        for addr, data in touch.tap_writes(button):
            ctx.write(addr, data, "tap " + name)


TOUCH = TouchKeys()
KEYS = {"c": say_coins, "n": TOUCH.step, "m": TOUCH.tap}
