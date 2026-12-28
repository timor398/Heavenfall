"""Run after every change: the unit tests, then every recording replayed and
compared with tests/replay (the kit's retroaccess/research/checkmod.py).

    python -I tools/replay_all.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mod"))
import paths  # noqa: E402
from retroaccess.research.checkmod import check  # noqa: E402

sys.exit(check(paths.ROOT, system=os.path.join(paths.MOD, "system.py")))
