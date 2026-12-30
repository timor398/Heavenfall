"""The base of the menus: follows a menu's own cursor, so that a move is said
at the press and not once the screen has slid and written its texts.

A menu's file gives KIND (its scene), BOXES (the text boxes it says itself),
at(mem) and parts(mem, ctx, at). If its places are in rows (lands, shelves,
worlds) it gives row(at) and row_words(mem, ctx, at) too: a new row is said
before the place, because a quick move cuts off what comes late. All else on
its screen (notices, the touch buttons) is said by a general reader of its
own, after the menu's words."""

from verticalblank.memory import Settled
from verticalblank.screen import Screen

from game import scene
from screens.after_results import AFTER_RESULTS
from screens.other_text import OtherText


class Rest(OtherText):
    """The general reader for what a menu doesn't say itself. A move hides
    those boxes for a while, and some places bring their own copy of the page:
    a box that comes back after a move with the same words is not said again."""

    def __init__(self, without=(), waits=True):
        super().__init__(without, waits)

    def reset(self):
        super().reset()
        self.told = {}      # box name -> words the menu said itself, None once they changed: only that is news
        self.before = {}    # box name -> words it had at the last move, until it comes back

    def moved(self):
        """The player moves: what was said may go off, and come back once."""
        self.before.update({key[1]: words for key, words in self.said.items()})

    def compare(self, mem, now):
        back = {key: self.before.pop(key[1], None) for key in now if key not in self.seen}
        for key, words in now.items():
            if self.told.get(key[1]) == words:
                self.said[key] = words
            elif key[1] in self.told:
                self.told[key[1]] = None
            if self.last_said(key) is None:
                old = next((k for k in (*self.said, *self.away)
                            if k[1] == key[1] and k not in now and self.last_said(k) == words), None)
                if old:
                    self.said.pop(old, None)
                    self.away.pop(old, None)
                    self.said[key] = words
                elif back.get(key) == words:
                    self.said[key] = words
        super().compare(mem, now)


class Menu(Screen):
    KIND = None
    BOXES = ()
    REST = Rest     # the reader for the rest; a menu with numbers to put in words has its own

    def __init__(self):
        self.rest = self.REST(without=self.BOXES)
        self.settled = Settled()
        self.last = None            # where the cursor was when last said
        self.keep = False           # left for a box over the menu: what was said stands

    def at(self, mem):
        """Where the cursor is, None while the menu isn't in the player's hands."""
        raise NotImplementedError

    def parts(self, mem, ctx, at):
        """What to say of that place, the name first; [] if it isn't known.
        Its row is not part of it: that is row_words."""
        raise NotImplementedError

    def row(self, at):
        """Which row (land, shelf, world) that place is in, None if in none."""
        return None

    def row_words(self, mem, ctx, at):
        """What to say of the row of that place, when it is a new one."""
        raise NotImplementedError

    def detect(self, mem):
        return scene.current(mem, self.KIND) is not None

    def watch(self, mem, ctx):
        AFTER_RESULTS.watch(mem)

    def on_enter(self, ctx):
        if not self.keep:
            self.last = None
            self.settled.reset()
        self.keep = False
        self.rest.on_enter(ctx)

    def on_exit(self, ctx):
        self.keep = getattr(ctx.active, "overlay", False) and not getattr(ctx.active, "talks", False)
        self.rest.on_exit(ctx)

    def answers(self, at):
        """Is this new place the answer to a press? Only then it cuts off speech."""
        return True

    def arriving(self, mem):
        """Is the player still coming in, so that the place is known soon?"""
        return False

    def update(self, mem, ctx):
        """The place first, then the rest: that waits while the place is on its way."""
        self.follow(mem, ctx)
        self.rest.hold = self.last is None and (self.settled.value is not None or self.arriving(mem))
        self.rest.update(mem, ctx)

    def follow(self, mem, ctx):
        """Say the chosen place when it changes. The first one after the menu
        opened, or after a talk, has to stay the same for two polls, because
        the game may still be building the menu."""
        at = self.at(mem)
        if at is None:
            self.settled.reset()
            return
        if at == self.last or (self.last is None and self.settled.update(at) is None):
            return
        parts = [part for part in self.parts(mem, ctx, at) if part]
        row = self.row(at)
        if parts and row is not None and (self.last is None or self.row(self.last) != row):
            parts = [part for part in self.row_words(mem, ctx, at) if part] + parts
        if self.at(mem) != at:
            return      # read in the middle of a move, the row changed and the place not yet: next poll
        answers = self.answers(at)
        self.last = at
        self.rest.moved()
        if not parts:
            ctx.log("%s: no words for %s" % (self.name, at))
            return
        ctx.announce(parts, "%s: {}" % self.name.upper(), interrupt=answers and not AFTER_RESULTS.waiting)
        AFTER_RESULTS.waiting = False
