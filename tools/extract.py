"""Unpack the game file into extracted/ (not in git), for research.

Usage: python -I tools/extract.py

extracted/code.bin      the program, as in memory from 00100000
extracted/romfs/...     every file in the game
extracted/text/<LANG>/  the texts as tab files: number, label, words
"""

import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mod"))
import paths  # noqa: E402

sys.path.insert(1, paths.KIT)
from retroaccess.systems.n3ds import game_program  # noqa: E402


def romfs_files(path):
    """(name, offset in the game file, size) of every file."""
    with open(path, "rb") as f:
        f.seek(0x120)
        off = struct.unpack("<I", f.read(4))[0] * 0x200
        f.seek(off + 0x1B0)
        base = off + struct.unpack("<I", f.read(4))[0] * 0x200 + 0x1000
        f.seek(base)
        head = struct.unpack("<10I", f.read(40))
        f.seek(base + head[3])
        dirs = f.read(head[4])
        f.seek(base + head[7])
        files = f.read(head[8])
    todo = [(0, "")]
    while todo:
        o, parent = todo.pop()
        _, sibling, child, first, _, n = struct.unpack_from("<6I", dirs, o)
        name = dirs[o + 24:o + 24 + n].decode("utf-16le")
        here = os.path.join(parent, name)
        if sibling != 0xFFFFFFFF and o:
            todo.append((sibling, parent))
        if child != 0xFFFFFFFF:
            todo.append((child, here))
        while first != 0xFFFFFFFF:
            _, following = struct.unpack_from("<II", files, first)
            at, size = struct.unpack_from("<QQ", files, first + 8)
            n = struct.unpack_from("<I", files, first + 28)[0]
            name = files[first + 32:first + 32 + n].decode("utf-16le")
            yield os.path.join(here, name), base + head[9] + at, size
            first = following


def sarc(data):
    """(name, bytes) of the files in a SARC archive."""
    count = struct.unpack_from("<H", data, 0x1A)[0]
    start = struct.unpack_from("<I", data, 0xC)[0]
    names = 0x20 + count * 16 + 8
    for k in range(count):
        _, at, a, b = struct.unpack_from("<4I", data, 0x20 + k * 16)
        q = names + (at & 0xFFFFFF) * 4
        yield data[q:data.index(b"\0", q)].decode(), data[start + a:start + b]


def msbt(data):
    """(label or "", UTF-16 bytes) of each text in an MSBT file."""
    labels, texts, o = {}, [], 0x20
    while o + 16 <= len(data):
        kind, size = data[o:o + 4], struct.unpack_from("<I", data, o + 4)[0]
        body = data[o + 16:o + 16 + size]
        if kind == b"LBL1":
            for g in range(struct.unpack_from("<I", body)[0]):
                n, p = struct.unpack_from("<II", body, 4 + 8 * g)
                for _ in range(n):
                    length = body[p]
                    name = body[p + 1:p + 1 + length].decode("ascii", "replace")
                    labels[struct.unpack_from("<I", body, p + 1 + length)[0]] = name
                    p += 5 + length
        elif kind == b"TXT2":
            n = struct.unpack_from("<I", body)[0]
            at = list(struct.unpack_from("<%dI" % n, body, 4)) + [size]
            texts = [body[at[i]:at[i + 1]] for i in range(n)]
        o += 16 + (size + 15 & ~15)
    return [(labels.get(i, ""), t) for i, t in enumerate(texts)]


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
