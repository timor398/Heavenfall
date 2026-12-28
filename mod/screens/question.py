"""Yes/No questions ("Wanna use 10 coins to challenge this gatekeeper?"): the
question, then the answer the arrow points at, and the answer again each
time the arrow moves. All words are the game's.

Every such question in the game is one shared layout (cmn_dialog_wdw): the
question, an upper and a lower answer, and an arrow beside the chosen one.
The game keeps no number for the choice that was found; the arrow's height
is it (recording "2026-11-27 yes no up and down"). The same box without the
arrow is a plain message: the general reader has it."""

from retroaccess.memory import Settled
from retroaccess.screen import Screen

from game import layers, panes

QUESTION, ANSWERS, ARROW = "confirmT", ("confirmUT", "confirmDT"), "menuU_arrow"
NEAR = 6        # the arrow is level with its answer (seen: exactly)


def chosen(arrow_y, answers):
    """The answer level with the arrow: answers are (name, y); None while it
    moves between them."""
    for name, y in answers:
        if abs(y - arrow_y) < NEAR:
            return name
    return None


class Question(Screen):
    name = "question"
    overlay = True      # a box over the screen: the general reader keeps what it said

    def __init__(self):
        self.layouts = layers.Layouts()
        self.settled = Settled(3)
        self.last = None

    def find(self, mem):
        """{name: pane} of the question showing with its arrow, or None."""
        screen, found = self.layouts.find(mem, (ARROW, QUESTION) + ANSWERS)
        if screen and all(self.layouts.visible(mem, screen, found[name])
                          for name in (ARROW, QUESTION) + ANSWERS):
            return found
        return None

    def detect(self, mem):
        return self.find(mem) is not None

    def on_enter(self, ctx):
        self.settled.reset()
        self.last = None

    def update(self, mem, ctx):
        found = self.find(mem)
        if not found:
            return
        answer = chosen(layers.place(mem, found[ARROW])[1],
                        [(name, layers.place(mem, found[name])[1]) for name in ANSWERS])
        question = panes.text(mem, found[QUESTION])
        now = self.settled.update((question, answer and panes.text(mem, found[answer])))
        if now is None or now[1] is None or now == self.last:
            return
        parts = [now[1]]
        if self.last is None or self.last[0] != now[0]:
            parts.insert(0, now[0])
        parts += ctx.position(ANSWERS.index(answer) + 1, len(ANSWERS))
        self.last = now
        ctx.announce([p for p in parts if p], "QUESTION %s: {}" % answer)
