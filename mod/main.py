"""Speech for Rhythm Heaven Megamix / Rhythm Paradise Megamix (3DS).
Runs next to RetroArch (Citra or Azahar core) or Azahar. Run: python -I main.py (Ctrl+C stops)."""

import os
import sys

try:
    import verticalblank  # noqa: F401
except ModuleNotFoundError:
    sys.exit("Vertical Blank is missing: the part all these mods share. This installs it:\n\n"
             "python -I -m pip install --force-reinstall "
             "https://github.com/timor398/VerticalBlank/archive/main.zip")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves it out
import paths  # noqa: E402,F401

if __name__ == "__main__":
    # Never played in RetroArch or Azahar, or more than one version and none runs: wait for the game, and say so.
    from verticalblank.speech import Speech
    from verticalblank.strings import Strings, joined
    import running
    _strings = Strings(paths.STRINGS)

    def _wait_for_game():
        Speech().say(joined([_strings["mod_name"], _strings["waiting_for_game"]]))
    paths.wait_for_game(_wait_for_game, print)
    running.choose(_wait_for_game, print)

from verticalblank.runner import run  # noqa: E402
import keys  # noqa: E402
from cues.sick_beats import SickBeats  # noqa: E402
from cues.skill_star import SkillStar  # noqa: E402
from screens.badges import Badges  # noqa: E402
from screens.cafe import Cafe  # noqa: E402
from screens.challenge_land import ChallengeLand  # noqa: E402
from screens.challenge_list import ChallengeList  # noqa: E402
from screens.challenge_train import ChallengeTrain  # noqa: E402
from screens.file_menu import FileMenu  # noqa: E402
from screens.game_list import GameList  # noqa: E402
from screens.goat import Goat  # noqa: E402
from screens.mascots import Mascots  # noqa: E402
from screens.memories import Memories  # noqa: E402
from screens.museum import Museum  # noqa: E402
from screens.other_text import OtherText  # noqa: E402
from screens.pause import Pause  # noqa: E402
from screens.question import Question  # noqa: E402
from screens.shop import Shop  # noqa: E402
from screens.street_pass import StreetPass  # noqa: E402
from screens.system_question import SystemQuestion  # noqa: E402
from screens.talk_choice import TalkChoice  # noqa: E402
from screens.talk_line import TalkLine  # noqa: E402
from screens.skip import Skip  # noqa: E402
from screens.tower import Tower  # noqa: E402
from screens.world_map import WorldMap  # noqa: E402
from settings import MENU  # noqa: E402
from system import SYSTEM  # noqa: E402
from strings import STRINGS  # noqa: E402
from game import skill_star, tickflow, views  # noqa: E402

BLOCKS = []     # reads are live (System.live)
# The first one showing speaks.
# - Question before Pause: the quit question opens over the pause menu.
# - TalkLine before the menus: while someone talks, only that is said.
# - OtherText last of those that speak: what the others don't handle.
# - After it only sounds, in watch().
SCREENS = [Skip(), FileMenu(), Question(), SystemQuestion(), Pause(), TalkChoice(), TalkLine(), ChallengeList(),
           ChallengeLand(), ChallengeTrain(), GameList(), Tower(), Cafe(), Shop(), Museum(),
           Goat(), StreetPass(), Badges(), Mascots(), Memories(), OtherText(),
           WorldMap(), SickBeats(), SkillStar()]
KEYS = keys.groups(MENU)
CONTROLS = keys.game_controls
# The dev server's own reports of this game: dev view NAME
VIEWS = {"texts": views.texts_view, "panes": views.panes_view, "scene": views.scene_view, "star": skill_star.view,
         "scripts": tickflow.view}

if __name__ == "__main__":
    run(STRINGS["mod_name"], BLOCKS, SCREENS, log_path=paths.LOG, strings=STRINGS, system=SYSTEM,
        keys=KEYS, views=VIEWS, menu=MENU, controls=CONTROLS)
