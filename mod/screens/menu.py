"""The base of the menus: follows a menu's own cursor, so that a move is said
at the press and not once the screen has slid and written its texts.

A menu's file gives KIND (its scene), BOXES (the text boxes it says itself),
at(mem) and parts(mem, ctx, at). All else on its screen (talk, notices,
"Saving...") is said by a general reader of its own, after the menu's words."""

from retroaccess.memory import Settled
from retroaccess.screen import Screen

from game import scene, talk
from screens.everything import Everything


class Rest(Everything):
    """The general reader for what a menu doesn't say itself. A move hides
    those boxes for a while, and some places bring their own copy of the page:
    the same box with the same words is then not said again."""

    BLINK = 40      # polls: the longest slide, to a tower, takes 1.4 s

    def __init__(self, without=(), waits=True):
        super().__init__(without, waits)

    def reset(self):
        super().reset()
        self.told = {}      # box name -> words the menu said itself, None once they changed: only that is news

    def compare(self, now):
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
        super().compare(now)


class Menu(Screen):
    KIND = None
    BOXES = ()
    REST = Rest     # the reader for the rest; a menu with numbers to put in words has its own

    def __init__(self):
        self.rest = self.REST(without=self.BOXES)
        self.settled = Settled()
        self.last = None            # where the cursor was when last said
        self.keep = False           # left for a box over the menu: what was said stands
        self.after_results = False  # a game's results showed, and are still being said

    def at(self, mem):
        """Where the cursor is, None while the menu isn't in the player's hands."""
        raise NotImplementedError

    def parts(self, mem, ctx, at):
        """What to say of that place, the name first; [] if it isn't known."""
        raise NotImplementedError

    def detect(self, mem):
        return scene.current(mem, self.KIND) is not None

    def watch(self, mem, ctx):
        self.after_results = self.after_results or scene.is_results(mem)

    def on_enter(self, ctx):
        if not self.keep:
            self.last = None
            self.settled.reset()
        self.keep = False
        self.rest.on_enter(ctx)
        self.rest.results = self.rest.results or self.after_results
        self.after_results = False

    def on_exit(self, ctx):
        self.keep = getattr(ctx.active, "overlay", False)
        self.rest.on_exit(ctx)

    def update(self, mem, ctx):
        self.follow(mem, ctx)
        self.rest.update(mem, ctx)

    def follow(self, mem, ctx):
        """Say the chosen place when it changes. The first one after the menu
        opened, or after a talk, has to stay the same for two polls, because
        the game may still be building the menu."""
        if talk.box_name(mem):
            self.last = None
            return
        at = self.at(mem)
        if at is None:
            self.settled.reset()
            return
        if at == self.last or (self.last is None and self.settled.update(at) is None):
            return
        parts = [part for part in self.parts(mem, ctx, at) if part]
        if self.at(mem) != at:
            return      # read in the middle of a move, the row changed and the place not yet: next poll
        self.last = at
        if not parts:
            ctx.log("%s: no words for %s" % (self.name, at))
            return
        ctx.announce(parts, "%s: {}" % self.name.upper(), interrupt=not self.rest.results)
        self.rest.results = False
