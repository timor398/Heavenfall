"""The game's layout panes: every text box, picture and group on a screen is
in memory by name (docs/memory-map.md). Names repeat between screens, so
they are looked up inside one screen's own tree. No speech here."""

import re
import struct

import system
from words import WORDS

RODATA, TEXT_BOX = system.VERSION.RODATA, system.VERSION.TEXT_BOX
CHILDREN, TEXT = 0x14, 0xA4
NAME, NAME_SIZE = 0x80, 0x18
LAYOUT, ROOT = 0x0C, 0x10       # in a screen object, in a layout
MAX_PANES, MAX_TEXT = 1000, 512


def nodes(mem, screen):
    """[(name, address, kind)] of every pane of a screen object, parents
    before children (empty if the screen isn't there, or is being built or
    torn down). One read per pane: it holds its kind, its name, its first
    child and the next pane beside it. A screen can have 80, and all of them
    are read as one opens."""
    def read(pane):
        data = mem.bytes(pane, NAME + NAME_SIZE)
        kind, beside = struct.unpack_from("<2I", data)
        child = struct.unpack_from("<I", data, CHILDREN)[0]
        return pane, kind, beside, child, data[NAME:].split(b"\0")[0].decode("latin-1")

    layout = mem.pointer(screen + LAYOUT)
    root = layout and mem.pointer(layout + ROOT)
    out, todo = [], [read(root)] if root else []
    while todo and len(out) < MAX_PANES:
        pane, kind, _beside, link, name = todo.pop()
        if kind not in RODATA:
            return []
        out.append((name, pane, kind))
        children = []
        while link != pane + CHILDREN and len(children) < MAX_PANES:
            children.append(read(link - 4))
            link = children[-1][2]
        todo += reversed(children)
    return out


def by_name(nodes):
    """{name: address} of those panes, in order, the first of each name."""
    found = {}
    for name, pane, _kind in nodes:
        found.setdefault(name, pane)
    return found


def tree(mem, screen):
    """{name: address} of every pane of a screen object."""
    return by_name(nodes(mem, screen))


def words_in(mem, pane, shown=None):
    """The words of the text boxes inside a pane (itself and everything under
    it), in order, each once; shown(mem, pane) leaves out hidden ones."""
    out, todo = [], [pane]
    while todo and len(out) < MAX_PANES:
        here = todo.pop()
        if mem.u32(here) not in RODATA:
            return []
        if shown is None or shown(mem, here):
            words = text(mem, here)
            if words and words not in out:
                out.append(words)
        link, end = mem.u32(here + CHILDREN), here + CHILDREN
        children = []
        while link != end and len(children) < MAX_PANES:
            children.append(link - 4)
            link = mem.u32(link)
        todo += reversed(children)
    return out


def name(mem, pane):
    return mem.bytes(pane + NAME, NAME_SIZE).split(b"\0")[0].decode("latin-1")


def is_pane(mem, address):
    return mem.u32(address) in RODATA


def named(mem, pane, wanted):
    """Is this still the pane of that name? (A screen's panes are rebuilt now
    and then, at the same places.)"""
    return is_pane(mem, pane) and name(mem, pane) == wanted


def text(mem, pane):
    """A text box's words ("" for none)."""
    at = mem.pointer(pane + TEXT) if mem.u32(pane) == TEXT_BOX else None
    if at is None:
        return ""
    units = []
    while len(units) < MAX_TEXT:
        piece = mem.bytes(at + 2 * len(units), 64)
        units += [piece[k] | piece[k + 1] << 8 for k in range(0, 64, 2)]
        end = text_end(units)
        if end is not None:
            return speakable(units[:end])
    return ""


def code_length(units, i):
    """How many units the formatting code at i takes (0: not a code). Codes
    hold zeros, so a zero in one is not the end of the text."""
    if units[i] == 0x0E:        # group, kind, size in bytes, that many bytes
        return 4 + (units[i + 3] + 1) // 2 if i + 3 < len(units) else 4
    return 3 if units[i] == 0x0F else 0     # end of a code: group, kind


def text_end(units):
    """Where the zero that ends the text is, None if it isn't there yet."""
    i = 0
    while i < len(units):
        if units[i] == 0:
            return i
        i += code_length(units, i) or 1
    return None


def speakable(units, numbers=None):
    """UTF-16 units as plain words: the game's formatting codes left out,
    its button pictures named (data/words.tsv), lines joined. numbers: words
    for the codes the game puts a number in, {(group, kind): words}."""
    out, i = [], 0
    while i < len(units):
        u = units[i]
        skip = code_length(units, i)
        if skip:
            out.append((numbers or {}).get(tuple(units[i + 1:i + 3]), ""))
            i += skip
            continue
        if 0xE000 <= u <= 0xF8FF:
            out.append(WORDS.get("glyph_%04x" % u, ""))
        else:
            out.append(chr(u))
        i += 1
    return " ".join("".join(out).split())


PARENT, FLAGS, PLACE = 0x0C, 0x44, 0x20     # in a pane
PANE_NAME = re.compile(rb"[TPNWBLR][A-Za-z0-9_]{2,15}\0")


def view(mem, ctx, args):
    """The dev server's "panes" view: every pane tree in the heap, with each
    text box's name, flags, place and words. Reads the whole heap (16 MB,
    about 70 ms with the search)."""
    start, size = system.SYSTEM.regions["heap"]
    heap = mem.bytes(start, size)
    found = {}
    for match in PANE_NAME.finditer(heap):
        pane = start + match.start() - NAME
        if pane % 4 == 0 and pane >= start and mem.u32(pane) in RODATA:
            found[pane] = mem.u32(pane)
    roots = {}
    for pane in found:
        top = pane
        for _ in range(30):
            parent = mem.u32(top + PARENT)
            if parent not in found:
                break
            top = parent
        roots.setdefault(top, []).append(pane)
    lines = ["%d panes in %d trees" % (len(found), len(roots))]
    for root, members in roots.items():
        lines.append("ROOT %08X %s vt %X flags %08X panes %d" % (
            root, name(mem, root), found[root], mem.u32(root + FLAGS), len(members)))
        for pane in sorted(members):
            if found[pane] == TEXT_BOX:
                x, y = struct.unpack("<2f", mem.bytes(pane + PLACE, 8))
                lines.append("   %08X %-18s flags %08X at %.0f,%.0f %r" % (
                    pane, name(mem, pane), mem.u32(pane + FLAGS), x, y, text(mem, pane)))
    return "\n".join(lines)
