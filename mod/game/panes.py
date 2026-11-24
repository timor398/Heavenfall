"""The game's layout panes: every text box, picture and group on a screen is
in memory by name (docs/memory-map.md). Names repeat between screens, so
they are looked up inside one screen's own tree. No speech here."""

import paths
import system
from retroaccess.words import Words

RODATA, TEXT_BOX = system.VERSION.RODATA, system.VERSION.TEXT_BOX
CHILDREN, TEXT = 0x14, 0xA4
NAME, NAME_SIZE = 0x80, 0x18
LAYOUT, ROOT = 0x0C, 0x10       # in a screen object, in a layout
MAX_PANES, MAX_TEXT = 1000, 512
WORDS = Words(paths.WORDS)


def tree(mem, screen):
    """{name: address} of every pane of a screen object (an empty one if the
    screen isn't there)."""
    found = {}
    layout = mem.pointer(screen + LAYOUT)
    root = layout and mem.pointer(layout + ROOT)
    todo = [root] if root else []
    while todo and len(found) < MAX_PANES:
        pane = todo.pop()
        if mem.u32(pane) not in RODATA:
            return {}           # being built or torn down
        name = mem.bytes(pane + NAME, NAME_SIZE).split(b"\0")[0].decode("latin-1")
        found.setdefault(name, pane)
        link, end = mem.u32(pane + CHILDREN), pane + CHILDREN
        children = []
        while link != end and len(children) < MAX_PANES:
            children.append(link - 4)
            link = mem.u32(link)
        todo += reversed(children)
    return found


def text(mem, pane):
    """A text box's words ("" for none)."""
    at = mem.pointer(pane + TEXT) if mem.u32(pane) == TEXT_BOX else None
    if at is None:
        return ""
    units = []
    while len(units) < MAX_TEXT:
        piece = mem.bytes(at + 2 * len(units), 64)
        piece = [piece[i] | piece[i + 1] << 8 for i in range(0, 64, 2)]
        if 0 in piece:
            units += piece[:piece.index(0)]
            break
        units += piece
    return speakable(units)


def speakable(units):
    """UTF-16 units as plain words: the game's formatting codes left out,
    its button pictures named (data/words.tsv), lines joined."""
    out, i = [], 0
    while i < len(units):
        u = units[i]
        if u == 0x0E and i + 3 < len(units):        # code: group, kind, size, bytes
            i += 4 + (units[i + 3] + 1) // 2
            continue
        if u == 0x0F:                               # end of a code: group, kind
            i += 3
            continue
        if 0xE000 <= u <= 0xF8FF:
            out.append(WORDS.get("glyph_%04x" % u, ""))
        else:
            out.append(chr(u))
        i += 1
    return " ".join("".join(out).split())
