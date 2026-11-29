"""The mod's own keys (while RetroArch is in front).

C: the coins, where the game shows them.
N, M: the touch buttons of the screen showing (game/touch.py): N steps to
the next and says its name in the game's words, M taps the one N last
said (or says the first, if N wasn't pressed on this screen). The tap says
nothing: the game's own sound and what comes next tell.
L: Sick Beats' sound, the beep or the game's laugh (cues/sick_beats.py);
plays the one chosen, no words."""

from cues.sick_beats import SICK_BEATS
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
    """The chosen button is remembered by its place on screen, as a finger
    would: a toggle (the Café's voice icon) swaps in another button with
    other words at the same place, and M taps that one again."""

    def __init__(self):
        self.chosen = None      # (names on this screen, index, place) last said

    def step(self, mem, ctx):
        found = touch.buttons(mem)
        if not found:
            ctx.log("KEY touch: no touch button here")
            return
        names = tuple(name for name, _button in found)
        at = 0 if not self.chosen or self.chosen[0] != names else (self.chosen[1] + 1) % len(names)
        self.chosen = (names, at, touch.place(mem, found[at][1]))
        ctx.log("KEY touch %d of %d: %s" % (at + 1, len(names), names[at]))
        ctx.say(names[at])

    def tap(self, mem, ctx):
        found = touch.buttons(mem)
        names = tuple(name for name, _button in found)
        if self.chosen and self.chosen[0] != names:     # the screen changed: the same place, if any
            same = [i for i, (_n, b) in enumerate(found) if touch.place(mem, b) == self.chosen[2]]
            self.chosen = (names, same[0], self.chosen[2]) if same else None
        if not found or not self.chosen:
            self.step(mem, ctx)         # nothing chosen on this screen yet: say the first
            return
        name, button = found[self.chosen[1]]
        for addr, data in touch.tap_writes(button):
            ctx.write(addr, data, "tap " + name)


TOUCH = TouchKeys()
KEYS = {"c": say_coins, "n": TOUCH.step, "m": TOUCH.tap, "l": SICK_BEATS.switch}
