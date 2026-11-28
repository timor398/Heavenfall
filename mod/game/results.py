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


# The rating after a game, a picture (layout epilogue_common): each rating's
# group (N_grading_hi, _ok, _ng) is always on; its logo (N_logo_hi...) shows
# only for the rating given (seen replaying "2026-11-27 score": N_logo_hi
# with Superb scores). Names of our words (data/words.tsv).
GRADES = (("N_logo_hi", "rating_superb"), ("N_logo_ok", "rating_ok"),
          ("N_logo_ng", "rating_try_again"))


class Grade:
    """The name of our words for the rating that shows after a game, or None."""

    def __init__(self):
        self.layouts = layers.Layouts()

    def __call__(self, mem):
        screen, found = self.layouts.find(mem, tuple(name for name, _ in GRADES))
        if screen is None:
            return None
        shown = [words for name, words in GRADES if self.layouts.visible(mem, screen, found[name])]
        return shown[0] if len(shown) == 1 else None


grade = Grade()
