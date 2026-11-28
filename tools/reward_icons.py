"""Research, once: while the StreetPass reward screen shows, find the reward
screen object and print its two icon animations (the screen's animations
1 and 2, "pattern_icon"), so we can see where the frame each settled on is
kept. From the code (docs/memory-map.md, "StreetPass reward"): the object's
+10 is a list of its animations; the frame is 0 coin, 1 copper, 2 gold,
3 silver. Reads memory only.

Usage: python -I tools/reward_icons.py
"""

import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mod"))
import system  # noqa: E402
from retroaccess.memory import LiveMemory  # noqa: E402

KINDS = range(0x4F5270, 0x4F52A4, 4)    # around the reward screen's function table


def main():
    mem = LiveMemory(system.SYSTEM.connect(timeout=2).read)
    start, size = system.SYSTEM.regions["heap"]
    heap = mem.bytes(start, size)
    for kind in KINDS:
        want, at = struct.pack("<I", kind), heap.find(struct.pack("<I", kind))
        while at != -1:
            if at % 4 == 0:
                obj = start + at
                anims = mem.u32(obj + 0x10)
                print("object %08X kind %X, animations at %08X" % (obj, kind, anims))
                if start <= anims < start + size:
                    for n in range(5):
                        anim = mem.u32(anims + 4 * n)
                        if start <= anim < start + size:
                            words = mem.bytes(anim, 0x60)
                            floats = struct.unpack("<24f", words)
                            print("  animation %d at %08X kind %08X" % (n, anim, mem.u32(anim)))
                            print("   ", " ".join("+%X=%g" % (4 * i, f) for i, f in enumerate(floats)
                                                  if f in (1.0, 2.0, 3.0)))
                            print("   ", words.hex(" ", 4))
            at = heap.find(want, at + 1)


if __name__ == "__main__":
    main()
