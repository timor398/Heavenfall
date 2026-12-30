"""Feeding the goat. Says what is on the launcher and how much is left, at each
launch and each change, and how full the goat's gauge is once it stops moving:
"18 turnips", "40%", "LV 2, 5%". On the screen these are pictures."""

from game import goat
from screens.menu import Menu, Rest
from strings import amount, local


class GoatRest(Rest):
    """The help line, with the names of the buttons that are pictures there."""

    BUTTONS = {"T_pad": "circle_pad_down", "T_key": "left_or_right"}

    def dress(self, mem, now, ctx):
        return {key: local(mem, self.BUTTONS[key[1]]).format(text=words) if key[1] in self.BUTTONS else words
                for key, words in now.items()}


class Goat(Menu):
    name = "goat"
    KIND = goat.KIND
    REST = GoatRest

    def at(self, mem):
        now, last = goat.feeding(mem), self.last
        if now is None or last is None:
            return now
        # said when it stops, and with the new level: a gauge that dropped has one coming
        moving = now.full is None and now.level < goat.MAX_LEVEL
        level_coming = None not in (now.full, last.full) and now.full < last.full and now.level == last.level
        return now._replace(full=last.full) if moving or level_coming else now

    def answers(self, at):
        """A launch or another kind is the player's press, the gauge is not."""
        return self.last is None or at[:2] != self.last[:2]

    def parts(self, mem, ctx, at):
        return feeding_words(at, self.last, lambda name, number: amount(mem, name, str(number)),
                             lambda: goat.level_words(mem, at.level))


def feeding_words(at, last, count, level):
    """What changed since last, all of it when that is None."""
    out = []
    if last is None or at[:3] != last[:3]:
        out.append(count(goat.AMMO[at.chosen], at.left))
        if at.loaded is not None:
            out.append(count(goat.AMMO[at.loaded], 1))
    if last is None or at.level != last.level:
        out.append(level())
    if at.full is not None and (last is None or (at.level, at.full) != (last.level, last.full)):
        out.append("%d%%" % at.full)
    return out
