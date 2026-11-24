"""Log what changes in the current scene object, the screen objects being
drawn, and the texts that show, 20 times a second. Reads memory only. For
finding a screen's state and cursor: the player makes a known sequence of
presses, then compare.

Usage: python -I tools/watch_scene.py "recordings/<date> <what>"
Writes watch.log there (stop with Ctrl+C). Words that change almost every
time are left out of the log after NOISY changes.

A line: seconds, then "scene +OFFSET old->new", "screen KIND +OFFSET ..." or
"text BOX: words".
"""

import os
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mod"))
import system  # noqa: E402
from game import layers, scene  # noqa: E402
from retroaccess.memory import LiveMemory  # noqa: E402
from retroaccess.retroarch import RetroArchError  # noqa: E402

NOISY = 60
SCREEN_BYTES = 0x80
MOST = 0x1000       # bytes of a scene object


def main():
    folder = sys.argv[1]
    os.makedirs(folder, exist_ok=True)
    mem = LiveMemory(system.SYSTEM.connect(timeout=2).read)
    texts = layers.Texts()
    counts = Counter()
    before, start = {}, time.time()
    with open(os.path.join(folder, "watch.log"), "a", encoding="utf-8") as out:
        out.write("start %s\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
        while True:
            try:
                here = mem.follow(scene.CURRENT, scene.OBJECT, 0)
                now = {}
                if here:
                    kind = mem.u32(here)
                    size = min(mem.u32(here - 12), MOST) & ~3     # from the heap's block header
                    now["scene kind"] = "%X at %X, %X bytes" % (kind, here, size)
                    data = mem.bytes(here, size)
                    for o in range(4, size, 4):
                        now["scene %X +%X" % (kind, o)] = data[o:o + 4][::-1].hex()
                for screen in layers.screens(mem):
                    data = mem.bytes(screen, SCREEN_BYTES)
                    name = "screen %X" % int.from_bytes(data[:4], "little")
                    now[name] = "drawn"
                    for o in range(0x10, SCREEN_BYTES, 4):
                        now["%s +%X" % (name, o)] = data[o:o + 4][::-1].hex()
                for (screen, box), words in texts.read(mem).items():
                    now["text " + box] = words
            except (RetroArchError, OSError):
                time.sleep(0.05)
                continue
            changes = []
            for key in sorted(set(before) | set(now)):
                if before and before.get(key) != now.get(key):
                    counts[key] += 1
                    if counts[key] < NOISY:
                        changes.append("%s %s->%s" % (key, before.get(key), now.get(key)))
            if changes:
                out.write("%7.2f  %s\n" % (time.time() - start, " | ".join(changes)))
                out.flush()
            elif not before:
                out.write("at first: %s\n" % now.get("scene kind"))
                out.flush()
            before = now
            time.sleep(0.05)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
