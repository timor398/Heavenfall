"""The unit tests once for every version of the game on this computer, side by
side.

    python -I tests/versions.py

What passed gets one line; what failed is shown whole."""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "mod"))
import paths  # noqa: E402


def main():
    command = [sys.executable, "-I", "-m", "unittest", "discover", "-s", os.path.join("tests", "unit")]
    running = {product: subprocess.Popen(command, cwd=ROOT, env={**os.environ, paths.ONLY: product}, text=True,
                                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
               for product in paths.games()}
    failed = not running
    for product, tests in running.items():
        said = tests.communicate()[0]
        failed |= tests.returncode != 0
        print("%s: %s" % (product, said if tests.returncode else said.strip().splitlines()[-1]))
    if not running:
        print("no game found")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
