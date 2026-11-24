"""The game's layout panes: every text box, picture and group on a screen is
in memory by name (docs/memory-map.md). Names repeat between screens, so
they are looked up inside one screen's own tree. No speech here."""

import system

RODATA, TEXT_BOX = system.VERSION.RODATA, system.VERSION.TEXT_BOX
CHILDREN, TEXT = 0x14, 0xA4
NAME, NAME_SIZE = 0x80, 0x18
LAYOUT, ROOT = 0x0C, 0x10       # in a screen object, in a layout
MAX_PANES, MAX_TEXT = 1000, 512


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
        for _ in range(MAX_PANES):
            if link == end:
                break
            todo.append(link - 4)
            link = mem.u32(link)
    return found


def text(mem, pane):
    """A text box's words ("" for none)."""
    at = mem.pointer(pane + TEXT) if mem.u32(pane) == TEXT_BOX else None
    if at is None:
        return ""
    data = b""
    while len(data) < MAX_TEXT:
        unit = mem.bytes(at + len(data), 2)
        if unit == b"\0\0":
            break
        data += unit
    return data.decode("utf-16le", "replace").replace("\n", " ").strip()
