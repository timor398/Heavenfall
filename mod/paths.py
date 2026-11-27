"""Where things are: one place for the mod, the tools and the tests. The
game file is never copied into this folder.

Nothing personal is written here. The game file is found by the kit's
settings.py: the most recent game in RetroArch's recent games whose product
code is a version this mod knows (mod/versions), or the person's settings
file. The mod needs it while playing too (the game's code and texts).
"""

import functools
import os

try:
    import retroaccess
    from retroaccess import settings
except ImportError:
    raise SystemExit("RetroAccessKit is not installed for this Python. Once, run:\n"
                     "  python -I <the RetroAccessKit folder>\\install.py")

MOD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(MOD)
KIT = os.path.dirname(os.path.dirname(os.path.abspath(retroaccess.__file__)))
DATA = os.path.join(ROOT, "data")
WORDS = os.path.join(DATA, "words.tsv")
LOG = os.path.join(MOD, "mod.log")
RECORDINGS = os.path.join(ROOT, "recordings")
EXTRACTED = os.path.join(ROOT, "extracted")


def _known_version(path):
    import versions
    return path.lower().endswith(".3ds") and versions.of(path) is not None


@functools.lru_cache(maxsize=None)
def game():
    """The game file's path (a decrypted .3ds of a known version)."""
    return settings.game_file("Megamix", _known_version,
                              "a decrypted Rhythm Heaven Megamix .3ds file of a supported version")


def have_game():
    try:
        game()
        return True
    except settings.Missing:
        return False
