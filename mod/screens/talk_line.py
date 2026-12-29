"""Someone talking: story talks, the people in the Café, the Perfect Campaign
notice. Follows the game's own talk box (game/talk.py), which has the whole
line from its first letter on, so a line is said as it starts. The speaker's
name comes before it when that is someone else.

While a line is on its way or on screen, nothing else on the screen is said.
Between the lines of a cutscene it is: its credits come there."""

from verticalblank.screen import Screen

from game import layers, talk
from screens.after_results import AFTER_RESULTS


class TalkLine(Screen):
    name = "talk"
    overlay = True      # a box over the screen: the general reader keeps what it said
    talks = True        # but a menu says its place again after it

    def __init__(self):
        self.last = None        # the line last said
        self.speaker = None     # the name last said in this talk

    def watch(self, mem, ctx):
        AFTER_RESULTS.watch(mem)
        if not talk.is_open(mem):
            self.last = self.speaker = None

    def detect(self, mem):
        return talk.going_on(mem)

    def update(self, mem, ctx):
        line = talk.line(mem)
        if line is None or line.key == self.last:
            return
        speaker = layers.beside(mem, line.pane, talk.NAME)
        named = bool(speaker) and speaker != self.speaker
        self.last, self.speaker = line.key, speaker
        ctx.announce(([speaker] if named else []) + [line.words],
                     "TEXT %s%s: {}" % (talk.NAME + " " if named else "", line.box),
                     interrupt=not AFTER_RESULTS.waiting)
        AFTER_RESULTS.waiting = False
