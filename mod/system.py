"""The console and the game version, for the mod and the research tools
(--system mod/system.py)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves it out
import paths  # noqa: E402

import versions  # noqa: E402
from verticalblank.systems.n3ds import N3ds  # noqa: E402

VERSION = versions.of(paths.game())
SYSTEM = N3ds(paths.game(), heap=VERSION.HEAP, extra=VERSION.RECORD_TOO)
