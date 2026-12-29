"""The mod's own keys (while the emulator is in front).

F1: the keys that work now. Control+M: the mod's settings, which have the
arrows, Enter and Escape while they are open (the kit's options.py).
C: the coins, where the game shows them.
N, M: the touch buttons of the screen showing. N steps to the next and says
its name in the game's words, M taps the one N last said (or says the first,
if N wasn't pressed on this screen). The tap says nothing: the game's own
sound and what comes next tell."""

from game import layers, touch
from verticalblank.actions import Action, Group, say_keys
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
    ctx.log("KEY coins: not shown here")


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
        ctx.say(", ".join([names[at]] + ctx.position(at + 1, len(names))))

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


def groups(menu):
    """All the keys. The settings first: open, they have their keys."""
    return [menu.keys(),
            Group("always", [Action("coins", "c", say_coins),
                             Action("next_touch", "n", TOUCH.step),
                             Action("tap_touch", "m", TOUCH.tap),
                             Action("settings", "ctrl_m", menu.toggle),
                             Action("help", "f1", say_keys)])]
