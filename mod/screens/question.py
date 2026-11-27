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
    AGAIN = 40      # polls before a screen's parts are looked up again

    def __init__(self):
        self.trees = {}     # screen -> (layout, polls left, {name: pane})
        self.settled = Settled(3)
        self.last = None

    def tree(self, mem, screen):
        layout = mem.u32(screen + panes.LAYOUT)
        known = self.trees.get(screen)
        if known and known[0] == layout and known[1] > 0:
            self.trees[screen] = (layout, known[1] - 1, known[2])
            return known[2]
        found = panes.tree(mem, screen)
        if found:           # empty: being built; look again next time
            self.trees[screen] = (layout, self.AGAIN, found)
        return found

    def find(self, mem):
        """(display, {name: pane}) of the question showing with its arrow, or
        None."""
        on = layers.screens(mem)
        self.trees = {s: t for s, t in self.trees.items() if s in on}
        for screen in on:
            found = self.tree(mem, screen)
            if ARROW not in found or QUESTION not in found:
                continue
            display = mem.u8(screen + layers.DISPLAY)
            if all(name in found and layers.shows(mem, found[name])
                   and layers.in_view(mem, found[name], display)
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
        self.last = now
        ctx.announce([p for p in parts if p], "QUESTION %s: {}" % answer)
