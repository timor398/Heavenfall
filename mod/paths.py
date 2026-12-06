"""Where things are: one place for the mod, the tools and the tests. The
game file is never copied into this folder.

Nothing personal is written here. The game file is found by the kit's
settings.py: the most recent game in RetroArch's recent games whose product
code is a version this mod knows (mod/versions), or the person's settings
file. The mod needs it while playing too (the game's code and texts).
"""

import functools
import os

# The kit: this game's own copy in kit/ (made by RetroAccessKit's sync.py;
# never edit it here).
import sys  # noqa: E402

MOD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(MOD)
KIT = os.path.join(ROOT, "kit")
if KIT not in sys.path:
    sys.path.insert(1, KIT)
from retroaccess import settings  # noqa: E402
DATA = os.path.join(ROOT, "data")
WORDS = os.path.join(DATA, "words.tsv")
NOT_SAID = os.path.join(DATA, "not_said.tsv")
LOG = os.path.join(MOD, "mod.log")


def kit_tool(name):
    """The start of a command line running one of the kit's tools, with the
    same kit this game uses (installed or not)."""
    return [sys.executable, "-I", "-c",
            "import sys; sys.path.insert(0, %r); from retroaccess.__main__ import main; "
            "sys.argv = ['retroaccess'] + sys.argv[1:]; sys.exit(main())" % KIT, name]


RECORDINGS = os.path.join(ROOT, "recordings")
EXTRACTED = os.path.join(ROOT, "extracted")


def _known_version(path):
    import versions
    return path.lower().endswith((".3ds", ".cci")) and versions.of(path) is not None


@functools.lru_cache(maxsize=None)
def game():
    """The game file's path (a decrypted .3ds of a known version)."""
    return settings.game_file("Megamix", _known_version,
                              "a decrypted Rhythm Heaven Megamix .3ds or .cci file of a supported version")


def have_game():
    try:
        game()
        return True
    except settings.Missing:
        return False


def wait_for_game(say, log, every=2.0):
    """Until the game file is found: say once that the game should be played,
    then look again every few seconds (RetroArch and Azahar note a game in
    their recent games once it is started). For someone who never played it
    in either."""
    import time
    told = False
    while True:
        try:
            return game()
        except settings.Missing as e:
            if not told:
                log(str(e).splitlines()[0])
                say()
                told = True
            time.sleep(every)
