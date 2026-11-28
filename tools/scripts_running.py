"""Research: twice a second, log every script runner in the heap (the script it
runs now and its position, the places to go back to), and every heap word
that holds one of the given script addresses. For finding where a scene's
script is run (docs/memory-map.md, "Tickflow"). Reads memory only.

Usage: python -I tools/scripts_running.py "recordings/<date> <what>" SCRIPT...
SCRIPT: hex addresses, e.g. 406020. Writes scripts.log there; stop with Ctrl+C.
"""

import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mod"))
import system  # noqa: E402
from game import tickflow  # noqa: E402
from retroaccess.memory import LiveMemory  # noqa: E402
from retroaccess.retroarch import RetroArchError  # noqa: E402


def main():
    folder, scripts = sys.argv[1], [int(a, 16) for a in sys.argv[2:]]
    os.makedirs(folder, exist_ok=True)
    mem = LiveMemory(system.SYSTEM.connect(timeout=2).read)
    start, size = system.SYSTEM.regions["heap"]
    began, last = time.time(), None
    with open(os.path.join(folder, "scripts.log"), "a", encoding="utf-8") as log:
        while True:
            try:
                heap = mem.bytes(start, size)
            except RetroArchError:
                time.sleep(1)
                continue
            lines = []
            for runner in tickflow.runners(mem):
                now = (mem.u32(runner + tickflow.NOW_START), mem.u32(runner + tickflow.NOW_AT))
                back = [(mem.u32(runner + tickflow.BACK + 8 * n), mem.u32(runner + tickflow.BACK + 8 * n + 4))
                        for n in range(tickflow.BACK_SLOTS)]
                back = ["%X@%X" % b for b in back if b[0]]
                lines.append("runner %08X now %X@%X back %s" % (runner, now[0], now[1], " ".join(back)))
            for script in scripts:
                want, at = struct.pack("<I", script), heap.find(struct.pack("<I", script))
                while at != -1:
                    if at % 4 == 0:
                        lines.append("word %08X holds %X" % (start + at, script))
                    at = heap.find(want, at + 1)
            if lines != last:
                log.write("%7.2f\n  %s\n" % (time.time() - began, "\n  ".join(lines)))
                log.flush()
                last = lines
            time.sleep(0.5)


if __name__ == "__main__":
    main()
