"""Run after every change: the unit tests (mod, kit), then every recording replayed
through the mod and compared with tests/replay/.

    python -I tools/replay_all.py
"""

import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mod"))
import paths  # noqa: E402

ok = True
for tests in (os.path.join(paths.ROOT, "tests", "unit"), os.path.join(paths.KIT, "tests")):
    ok = subprocess.call([sys.executable, "-I", "-m", "unittest", "discover", "-q",
                          "-s", tests, "-t", tests]) == 0 and ok
same = subprocess.call([
    sys.executable, "-I", os.path.join(paths.KIT, "research", "replay.py"),
    os.path.join(paths.MOD, "main.py"), "--system", os.path.join(paths.MOD, "system.py"),
    "--all", paths.RECORDINGS, "--out", os.path.join(paths.ROOT, "tests", "replay"),
] + sys.argv[1:]) == 0
sys.exit(0 if ok and same else 1)
