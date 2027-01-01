"""The mod's own keys (while the emulator is in front).

Control+F1: the buttons the game shows, then the mod's keys that work now. Control+M: the mod's settings, which have the
arrows, Enter and Escape while they are open (the kit's options.py).
C: the coins, where the game shows them.
F: the Flow Balls, everywhere but in the title and file menu. Only the Café and
the shop show them, so they come from the save data.
Control+Right, Control+Left, Control+Enter: the touch buttons, on a screen that
has them. The arrows step through them and say each name in the game's words,
Enter taps the one last said on that screen, also after going away and back.
With none said there yet it does nothing. The kit keeps these keys from the
game (hold_back in the kit). The tap
says nothing: the button's own sound and what comes next tell.

On a controller, with the left trigger held: Right, Left and A for the touch
buttons, Up for the coins, Down for the Flow Balls, Select for the settings, Start for the keys."""

import paths
from game import layers, medals, sound, touch
from game.language import QuietLines
from verticalblank.actions import Action, Group, say_keys
from verticalblank.strings import joined
from strings import amount, local

COINS = "moneyT"
HINTS = QuietLines(paths.QUIET_LINES)


def game_controls(mem):
    """What the game itself shows about its buttons now, for the key help: also
    with the setting "button hints" off."""
    hints = HINTS.get(mem, "hints")
    return list(dict.fromkeys(words for words in layers.Texts().read(mem).values() if words in hints))


def say_coins(mem, ctx):
    """The coins, if the game is showing them."""
    for (screen, name), words in layers.Texts().read(mem).items():
        if name == COINS:
            said = local(mem, "coins").format(number=words)
            ctx.log("KEY coins: " + said)
            ctx.say(said)
            return
    ctx.log("KEY coins: not shown here")



def say_flow_balls(mem, ctx):
    """How many Flow Balls the player has."""
    number = medals.flow_balls(mem)
    if number is None:
        ctx.log("KEY Flow Balls: no file is played")
        return
    said = amount(mem, "flow_balls", str(number))
    ctx.log("KEY Flow Balls: " + said)
    ctx.say(said)


class TouchKeys:
    """Every page keeps its own chosen button, so that the tap key taps it again when
    the player comes back there. It is found by its name, or else by its place
    on screen, as a finger would: a toggle (the Café's voice icon) swaps in
    another button with other words at the same place."""

    def __init__(self):
        self.chosen = {}        # page -> (name, place) of the button last said there

    def at(self, mem, page, found):
        """The index of the page's chosen button, None if it has none."""
        if page not in self.chosen:
            return None
        name, place = self.chosen[page]
        by_name = (i for i, (known, _button) in enumerate(found) if known == name)
        by_place = (i for i, (_name, button) in enumerate(found) if touch.place(mem, button) == place)
        return next(by_name, next(by_place, None))

    def step(self, mem, ctx, by=1):
        page, found = touch.page(mem)
        if not found:
            ctx.log("KEY touch: no touch button here")
            return
        last = self.at(mem, page, found)
        at = min(by, 0) % len(found) if last is None else (last + by) % len(found)
        name, button = found[at]
        self.chosen[page] = (name, touch.place(mem, button))
        ctx.log("KEY touch %d of %d: %s" % (at + 1, len(found), name))
        ctx.say(joined([name] + ctx.position(at + 1, len(found))))

    def tap(self, mem, ctx):
        page, found = touch.page(mem)
        at = self.at(mem, page, found)
        if at is None:
            ctx.log("KEY touch: nothing to tap, no button chosen here (%d on screen)" % len(found))
            return
        name, button = found[at]
        for addr, data in self.sound(mem, ctx, name, button) + touch.tap_writes(button):
            ctx.write(addr, data, "tap " + name)

    def sound(self, mem, ctx, name, button):
        """What to write for the button's own sound, [] if it has none."""
        number = touch.tap_sound(mem, button)
        if number is None:
            return []
        writes = sound.play_writes(mem, number)
        if writes is None:
            ctx.log("KEY touch: no free place for the sound %X of %s" % (number, name))
        return writes or []


TOUCH = TouchKeys()


def groups(menu):
    """All the keys. The settings first: open, they have their keys."""
    return [menu.keys(),
            Group("touch", [Action("next_touch", "ctrl_right", TOUCH.step, button="right"),
                            Action("previous_touch", "ctrl_left", lambda mem, ctx: TOUCH.step(mem, ctx, -1), button="left"),
                            Action("tap_touch", "ctrl_enter", TOUCH.tap, button="a")], live=lambda mem: bool(touch.buttons(mem))),
            Group("always", [Action("coins", "c", say_coins, button="up"),
                             Action("flow_balls", "f", say_flow_balls, button="down"),
                             Action("settings", "ctrl_m", menu.toggle, button="select"),
                             Action("help", "ctrl_f1", say_keys, button="start")])]
