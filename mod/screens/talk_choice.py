"""Talk choices: answers to pick at the end of someone's line ("ARE YOU
PREPARED FOR THIS CHALLENGE?": "You know it!", "Nope!"). One shared layout in
the game (cmn_select_talk), up to three answers, all words the game's.

The line itself was said by the general reader before the answers came in.
The answers are said in order when they appear; then, as the player moves,
the chosen one. The answers' screen keeps the cursor at +48: 0 the first
answer (seen live with "I'll do it!" / "Not right now...", 2026-12-06,
save state 92; the code: the talk's +104 points at this screen)."""

from retroaccess.memory import Settled
from retroaccess.screen import Screen

from game import layers, panes

ANSWER, MOST = "select_talk_%02dT", 3
CURSOR = 0x48


class TalkChoice(Screen):
    name = "talk choice"
    overlay = True      # a box over the screen: the general reader keeps what it said

    def __init__(self):
        self.layouts = layers.Layouts()
        self.settled = Settled(3)
        self.last = None

    def answers(self, mem):
        """(the answers showing in order, the chosen one or None); ((), None)
        if none show."""
        screen, found = self.layouts.find(mem, (ANSWER % 0,))
        if screen is None:
            return (), None
        out, chosen = [], None
        cursor = mem.u32(screen + CURSOR)
        for n in range(MOST):
            pane = found.get(ANSWER % n)
            if pane and self.layouts.visible(mem, screen, pane):
                words = panes.text(mem, pane)
                if words:           # "cancel" is a blank answer: B
                    out.append(words)
                    if n == cursor:
                        chosen = words
        return tuple(out), chosen

    def detect(self, mem):
        return bool(self.answers(mem)[0])

    def on_enter(self, ctx):
        self.settled.reset()
        self.last = None

    def update(self, mem, ctx):
        now = self.settled.update(self.answers(mem))
        if not now or not now[0] or now == self.last:
            return
        answers, chosen = now
        if self.last is None or self.last[0] != answers:
            parts = list(answers)
            if chosen and chosen != answers[0]:
                parts.append(chosen)        # not on the first: say where it is
                parts += ctx.position(answers.index(chosen) + 1, len(answers))
            ctx.announce(parts, "TALK CHOICE: {}")
        elif chosen:
            ctx.announce([chosen] + ctx.position(answers.index(chosen) + 1, len(answers)),
                         "TALK CHOICE chosen: {}")
        self.last = now
