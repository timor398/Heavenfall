"""The Challenge Train between two games: the map, and on the lower screen the
page of the next game. No speech here. docs/memory-map.md, "The Challenge
Train between two games"."""

import system
from game import scene

KIND = system.VERSION.CHALLENGE_TRAIN_SCENE
STEP, CHOOSING = 0xA8, 2        # what the scene is doing (its update, 00298E4C)
BACK = 0x34C                    # just back from a game: how it went is not handled yet
STOP, NONE = 0x344, 0xFF        # the stop the train is at; none before the first
# The next game's page: its name (cmn_cursorU), the rest (stageinfoD)
PAGE = {"titleT_game1", "explainT", "ruleT", "aimT", "practiceT", "T_tempo"}


def page_is_old(mem):
    """Is this the train, with a page that is not the next game's? After a
    game the page still holds the one just played while the train moves on
    (steps 5, 6 and 8), and before the first game it is empty; the game
    writes the new page as it goes to step 2."""
    here = scene.current(mem, KIND)
    return here is not None and (mem.u32(here + STEP) != CHOOSING or bool(mem.u8(here + BACK))
                                 or mem.u8(here + STOP) == NONE)
