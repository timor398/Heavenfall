"""Research: log when the Skill Star picture shows, 20 times a second. Finds
every screen drawn whose layout has panes with "star" in their name (the
shared star, layout cmn_star in EUlayout/campaign), and logs which of those
panes show, with their place and size, whenever that changes. Also logs the
texts that show, for timing, and the star manager's fields. Reads memory only.

Usage: python -I tools/watch_star.py "recordings/<date> <what>"
Writes star.log there; stop with Ctrl+C.
"""

import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mod"))
import system  # noqa: E402
from game import layers, panes  # noqa: E402
from retroaccess.memory import LiveMemory  # noqa: E402
from retroaccess.retroarch import RetroArchError  # noqa: E402


STAR = 0x54F018     # the star manager (from the code: the star command, 001E78D8,
                    # sets its +10 and +14; +4 the star screen, its +38 on)


def main():
    folder = sys.argv[1]
    os.makedirs(folder, exist_ok=True)
    mem = LiveMemory(system.SYSTEM.connect(timeout=2).read)
    texts, began, last = layers.Texts(), time.time(), None
    with open(os.path.join(folder, "star.log"), "a", encoding="utf-8") as log:
        while True:
            try:
                now = []
                for screen in layers.screens(mem):
                    found = panes.tree(mem, screen)
                    stars = sorted(n for n in found if "star" in n.lower())
                    if not stars:
                        continue
                    for name in stars:
                        pane = found[name]
                        if layers.shows(mem, pane):
                            x, y = layers.place(mem, pane)
                            m = struct.unpack("<8f", mem.bytes(pane + layers.MATRIX, 32))
                            now.append("screen %X %s at (%d, %d) scale %.2f alpha %d" % (
                                mem.u32(screen), name, x, y, m[0], mem.bytes(pane + layers.FLAGS, 2)[1]))
                star = mem.pointer(STAR)
                if star:
                    now.append("manager +10 %d +14 %.1f, screen +38 %s" % (
                        mem.u8(star + 0x10), struct.unpack("<f", mem.bytes(star + 0x14, 4))[0],
                        mem.u8(mem.u32(star + 4) + 0x38) if mem.pointer(star + 4) else "-"))
                words = sorted("%s: %s" % (k[1], w) for k, w in texts.read(mem).items())
            except RetroArchError:
                time.sleep(1)
                continue
            state = (now, words)
            if state != last:
                log.write("%7.2f\n  %s\n" % (time.time() - began, "\n  ".join(now + words) or "(nothing)"))
                log.flush()
                last = state
            time.sleep(0.05)


if __name__ == "__main__":
    main()
