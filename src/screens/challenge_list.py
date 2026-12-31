"""Challenge Land's wheel of challenges. Says the world when that changed, the
name, "Clear" once it is cleared, "Super Hard!" if it is, the place and the
description. The charge and the help are said by the general reader.

Once a challenge is chosen, its sign shows some of the same words: only what
wasn't said on the wheel is said there. After the Yes/No question (a box over
the wheel) the challenge isn't said again."""

import system
from game import challenge
from screens.menu import Menu, Rest


class ChallengeRest(Rest):
    def reset(self):
        super().reset()
        self.chosen = ()        # the words the menu said of the chosen challenge
        self.on_wheel = set()   # all words of the wheel, to leave out on the sign

    def dress(self, mem, now, ctx):
        step = challenge.wheel_step(mem)
        if step == challenge.WHEEL_CHOOSING:
            self.on_wheel = {*self.chosen, *now.values()}
        elif step is not None and step >= challenge.SIGN:
            return {key: words for key, words in now.items() if words not in self.on_wheel}
        return now


class ChallengeList(Menu):
    name = "challenge list"
    KIND = system.VERSION.CHALLENGE_SCENE
    # The wheel is there twice, for the slide to another world: c the world
    # it is at, p the one before. "Super Hard!" is T_Hard.
    BOXES = ("c_nameT", "p_nameT", "explainT", *("T_%s_stage_%02d" % (wheel, n) for wheel in "cp" for n in range(6)),
             *("T_Hard_%02d" % n for n in range(12)))
    REST = ChallengeRest

    def detect(self, mem):
        return challenge.wheel_step(mem) is not None

    def arriving(self, mem):
        return challenge.wheel_step(mem) == challenge.WHEEL_COMING

    def at(self, mem):
        return challenge.chosen(mem)

    def follow(self, mem, ctx):
        """After the sign, a wheel that comes back is said anew."""
        if challenge.wheel_step(mem) >= challenge.SIGN:
            self.last = None
        super().follow(mem, ctx)

    def parts(self, mem, ctx, at):
        self.rest.chosen = name, cleared, hard, about = challenge.words(mem, at.number)
        return [name, cleared, hard] + ctx.position(*at.position) + [about]

    def row(self, at):
        return at.world

    def row_words(self, mem, ctx, at):
        return [challenge.world_name(mem, at.world)]
