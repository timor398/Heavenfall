"""Where things are: one place for the mod, the tools and the tests.

The game file is never copied into this folder. The kit's gamefile.py finds
it: a file whose product code is a version this mod knows (mod/versions). The
mod needs it while playing too, for the game's code and texts."""

import functools
import os
import time

import versions
from verticalblank import settings
from verticalblank.gamefile import accepted, candidates, game_file

MOD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(MOD)
DATA = os.path.join(ROOT, "data")
STRINGS = os.path.join(DATA, "strings")
QUIET_LINES = os.path.join(DATA, "quiet_lines.txt")
SETTINGS = os.path.join(ROOT, "settings.txt")       # what the player chose in the settings menu
LOG = os.path.join(MOD, "mod.log")
EXTRACTED = os.path.join(ROOT, "extracted")
ONLY = "MEGAMIX_VERSION"        # an environment variable: take only this product code (running.py, tests/versions.py)


def known_version(path):
    if not path.lower().endswith((".3ds", ".cci")) or versions.of(path) is None:
        return False
    return versions.product(path) == os.environ.get(ONLY, versions.product(path))


@functools.lru_cache(maxsize=None)
def game():
    """The game file's path (a decrypted .3ds of a known version)."""
    return game_file(known_version, "a decrypted Rhythm Heaven Megamix .3ds or .cci file of a supported version")


def games():
    """{product code: a game file} of every version found on this computer."""
    found = {}
    for path in candidates([]):
        if os.path.isfile(path) and accepted(path, known_version, []):
            found.setdefault(versions.product(path), path)
    return found


def only(product):
    """From now on, take the game file of this version."""
    os.environ[ONLY] = product
    game.cache_clear()


def have_game():
    try:
        game()
        return True
    except settings.Missing:
        return False


def wait_for_game(say, log, every=2.0):
    """Until the game file is found: say once that the game should be played,
    then look again every few seconds. For someone who never played it in
    RetroArch or Azahar: both note a game once it is started."""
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
