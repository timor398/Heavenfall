"""Unpack the game file into extracted/ (not in git), for research.

Usage: python -I tools/extract.py

extracted/code.bin      the program, as in memory from 00100000
extracted/romfs/...     every file in the game
extracted/text/<LANG>/  the texts as tab files: number, label, words
"""

import os
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mod"))
import paths  # noqa: E402

sys.path.insert(1, paths.KIT)
from retroaccess.systems.n3ds import game_program  # noqa: E402
from retroaccess.systems.n3ds_files import msbt, romfs_files, sarc  # noqa: E402


def main():
    out = paths.EXTRACTED
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "code.bin"), "wb") as f:
        f.write(game_program(paths.GAME)[0])
    count = 0
    with open(paths.GAME, "rb") as g:
        for name, at, size in romfs_files(paths.GAME):
            target = os.path.join(out, "romfs", name)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            g.seek(at)
            data = g.read(size)
            with open(target, "wb") as f:
                f.write(data)
            count += 1
            if name.endswith("pajama.zlib"):
                lang = os.path.basename(os.path.dirname(name))
                folder = os.path.join(out, "text", lang)
                os.makedirs(folder, exist_ok=True)
                for part, body in sarc(zlib.decompress(data[4:])):
                    if not body.startswith(b"MsgStdBn"):
                        continue
                    part = os.path.basename(part)[:-5] + ".tsv"
                    with open(os.path.join(folder, part), "w", encoding="utf-8") as f:
                        for i, (label, text) in enumerate(msbt(body)):
                            words = text.decode("utf-16le", "replace").rstrip("\0")
                            f.write("%d\t%s\t%s\n" % (i, label, repr(words)[1:-1]))
    print("%d files" % count)


if __name__ == "__main__":
    main()
