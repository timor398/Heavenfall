"""Where things are: one place for the mod, the tools and the tests.

The game file is never copied into this folder. The kit's gamefile.py finds
it: a file whose product code is a version this mod knows (src/versions). The
mod needs it while playing too, for the game's code and texts."""

import functools
import os
import time

import versions
from verticalblank import settings
from verticalblank.gamefile import accepted, candidates, game_file, open_now

MOD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(MOD)
DATA = os.path.join(ROOT, "data")
STRINGS = os.path.join(DATA, "strings")
QUIET_LINES = os.path.join(DATA, "quiet_lines.txt")
SETTINGS = os.path.join(ROOT, "settings.txt")       # what the player chose in the settings menu
SKILL_STAR = os.path.join(ROOT, "skill_star.wav")     # the player's own, if there is one
GAME_SOUNDS = os.path.join(ROOT, "game_sounds")     # made from the game file (game/samples.py)
LOG = os.path.join(ROOT, "mod.log")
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


def other_game():
    """The 3DS game that a running emulator has open, when this mod doesn't know it, or None."""
    return next((path for path in open_now([]) if path.lower().endswith((".3ds", ".cci"))
                 and not accepted(path, known_version, [])), None)


def wait_for_game(say, log, every=2.0):
    """Until the game file is found: say once that the game should be played,
    or that the one that runs is no version this mod knows (say gets its file),
    then look again every few seconds. For someone who never played it in an
    emulator: once it runs, the emulator has the file open."""
    told = set()
    while True:
        try:
            return game()
        except settings.Missing as e:
            other = other_game()
            if other not in told:
                log("no version this mod knows: " + other if other else str(e).splitlines()[0])
                say(other)
                told.add(other)
            time.sleep(every)
