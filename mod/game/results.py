"""The results after a game: numbers the game draws as pictures, read from
memory (docs/memory-map.md). No speech here."""

import system
from game import language, layers

GAUGE = system.VERSION.RESULT_GAUGE     # the screen that counts the score up
SHOWN, FINAL = 0xDC, 0xE0               # in it: the number shown, the score (hundredths)
RECORD = "T_hiscore"                    # the "High Score" sign: a new record
SCORE = ("layout.msbt", "museumU_paper_scoreT")     # the game's word "Score"


class Score:
    """The score as the game shows it, once it has finished counting up: "94"
    after a "High Score" sign, else "Score, 94" (the game's word). None
    before, or when no results show."""

    def __init__(self):
        self.layouts = layers.Layouts()
        self.last = None    # (screen, score) -> words: decided once, then kept

    def __call__(self, mem):
        for screen in layers.screens(mem):
            if mem.u32(screen) == GAUGE:
                shown, final = mem.u32(screen + SHOWN), mem.u32(screen + FINAL)
                if final and shown == final:
                    return self.words(mem, screen, final // 100)    # 91.90 shows as 91
        self.last = None
        return None

    def words(self, mem, screen, points):
        if self.last and self.last[0] == (screen, points):
            return self.last[1]
        where, found = self.layouts.find(mem, (RECORD,))
        record = where is not None and self.layouts.visible(mem, where, found[RECORD])
        words = str(points) if record else "%s, %d" % (language.game_text(mem, *SCORE), points)
        self.last = ((screen, points), words)
        return words


score = Score()
