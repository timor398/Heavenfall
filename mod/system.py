"""The console and the game version, for the mod and the research tools
(--system mod/system.py)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves it out
import paths  # noqa: E402

sys.path.insert(1, paths.KIT)

import versions  # noqa: E402
from retroaccess.systems.n3ds import N3ds  # noqa: E402

VERSION = versions.of(paths.GAME)
SYSTEM = N3ds(paths.GAME, heap=VERSION.HEAP, extra=VERSION.RECORD_TOO)
