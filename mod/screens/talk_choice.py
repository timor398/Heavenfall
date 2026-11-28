"""Talk choices: answers to pick at the end of someone's line ("ARE YOU
PREPARED FOR THIS CHALLENGE?": "You know it!", "Nope!"). One shared layout in
the game (cmn_select_talk), up to three answers, all words the game's.

The line itself was said by the general reader before the answers came in.
The answers are said in order when they appear. Which one is chosen is not
known yet (the layout has cursor_00P to 02P; to be recorded)."""

from retroaccess.memory import Settled
from retroaccess.screen import Screen

from game import layers, panes

ANSWER, MOST = "select_talk_%02dT", 3


class TalkChoice(Screen):
    name = "talk choice"
    overlay = True      # a box over the screen: the general reader keeps what it said

    def __init__(self):
        self.layouts = layers.Layouts()
        self.settled = Settled(3)
        self.last = None

    def answers(self, mem):
        """The answers showing, in order (empty if none)."""
        screen, found = self.layouts.find(mem, (ANSWER % 0,))
        if screen is None:
            return ()
        out = []
        for n in range(MOST):
            pane = found.get(ANSWER % n)
            if pane and self.layouts.visible(mem, screen, pane):
                words = panes.text(mem, pane)
                if words:           # "cancel" is a blank answer: B
                    out.append(words)
        return tuple(out)

    def detect(self, mem):
        return bool(self.answers(mem))

    def on_enter(self, ctx):
        self.settled.reset()
        self.last = None

    def update(self, mem, ctx):
        now = self.settled.update(self.answers(mem))
        if not now or now == self.last:
            return
        self.last = now
        ctx.announce(list(now), "TALK CHOICE: {}")
