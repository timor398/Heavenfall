"""Speech for Rhythm Heaven Megamix / Rhythm Paradise Megamix (3DS).
Runs next to RetroArch (Citra or Azahar core) or Azahar. Run: python -I main.py (Ctrl+C stops)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves it out
import paths  # noqa: E402,F401  (says how to install the kit if it is missing)

if __name__ == "__main__":
    # Never played in RetroArch or Azahar: wait for the game, and say so.
    from retroaccess.speech import Speech
    from retroaccess.words import Words
    _words = Words(paths.WORDS)
    paths.wait_for_game(lambda: Speech().say(_words["mod_name"] + ", " + _words["waiting_for_game"]),
                        print)

from retroaccess.runner import run  # noqa: E402
from keys import KEYS  # noqa: E402
from cues.sick_beats import SICK_BEATS  # noqa: E402
from cues.skill_star import SkillStar  # noqa: E402
from screens.challenge_list import ChallengeList  # noqa: E402
from screens.everything import Everything  # noqa: E402
from screens.file_menu import FileMenu  # noqa: E402
from screens.pause import Pause  # noqa: E402
from screens.question import Question  # noqa: E402
from screens.talk_choice import TalkChoice  # noqa: E402
from screens.skip import Skip  # noqa: E402
from system import SYSTEM  # noqa: E402
from words import WORDS  # noqa: E402

BLOCKS = []     # reads are live (System.live)
SCREENS = [Skip(), FileMenu(), Question(), Pause(), TalkChoice(), ChallengeList(), Everything(),     # Question before Pause: the quit question opens over the pause menu     # Everything last of those that speak: what the others don't handle
           SICK_BEATS, SkillStar()]     # a sound only, in watch(): never takes a poll from the others

if __name__ == "__main__":
    SICK_BEATS.load_setting()   # not in a replay: that always has the beep
    run(WORDS["mod_name"], BLOCKS, SCREENS, log_path=paths.LOG, words=WORDS, system=SYSTEM,
        keys=KEYS)
