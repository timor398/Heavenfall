"""The Challenge Train between two games: the page of the next game. A general
reader, because which of the page's texts count is only known by which show;
the game writes them all at the press. The page is said as a whole at each
stop and for each game chosen there."""

import system
from game import challenge, scene
from screens.other_text import OtherText
from settings import DESCRIPTION

NAME = challenge.PAGE[0]


class ChallengeTrain(OtherText):
    name = "Challenge Train"
    PARTS = {"explainT": DESCRIPTION}
    MINE = set(challenge.PAGE) | {"position"}

    def __init__(self):
        super().__init__()
        self.stop = None        # the Stop whose page was last said

    def detect(self, mem):
        return scene.current(mem, system.VERSION.CHALLENGE_TRAIN_SCENE) is not None

    def dress(self, mem, now, ctx):
        stop = challenge.stop(mem)
        if stop is None:
            return {key: words for key, words in now.items() if key[1] not in challenge.PAGE}
        if stop != self.stop and any(key[1] == NAME for key in now):
            self.stop = stop
            self.forget()
        if stop.games > 1:
            now = self.add(now, "position", "".join(ctx.position(stop.which + 1, stop.games)), NAME)
        return now

    def forget(self):
        """Take the page as not said, and cut off the one before."""
        for known in (self.said, self.away, self.seen):
            for key in [key for key in known if key[1] in self.MINE]:
                self.gone = self.gone or known is self.said
                del known[key]
