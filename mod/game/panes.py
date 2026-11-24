"""The game's layout panes: every text box, picture and group on a screen is
in memory by name (docs/memory-map.md). No speech here."""

import system
from retroaccess.retroarch import RetroArchError

KINDS, TEXT_BOX = system.VERSION.PANE_KINDS, system.VERSION.TEXT_BOX
HEAP, HEAP_SIZE = system.SYSTEM.regions["heap"]
PARENT, FLAGS, OPACITY, NAME, TEXT = 0x0C, 0x44, 0x45, 0x80, 0xA4
MAX_TEXT = 512      # bytes
MAX_DEPTH = 32


def is_pane(mem, addr, name):
    try:
        return (mem.u32(addr) in KINDS
                and mem.bytes(addr + NAME, len(name) + 1) == name.encode() + b"\0")
    except RetroArchError:
        return False


def find(mem, names):
    """{name: address} of the panes with these names in the heap (the first
    of each; names that aren't there are left out). Reads the whole heap."""
    heap = mem.bytes(HEAP, HEAP_SIZE)
    found = {}
    for name in names:
        want = name.encode() + b"\0"
        at = heap.find(want)
        while at >= 0:
            addr = HEAP + at - NAME
            if addr >= HEAP and addr % 4 == 0 and is_pane(mem, addr, name):
                found[name] = addr
                break
            at = heap.find(want, at + 1)
    return found


def visible(mem, addr):
    """Is the pane on, with all its parents, and not faded out?"""
    for _ in range(MAX_DEPTH):
        if not mem.u8(addr + FLAGS) & 1 or not mem.u8(addr + OPACITY):
            return False
        addr = mem.u32(addr + PARENT)
        if not addr:
            return True
    return False


def text(mem, addr):
    """A text box's words ("" for none)."""
    at = mem.pointer(addr + TEXT)
    if at is None or mem.u32(addr) != TEXT_BOX:
        return ""
    data = b""
    while len(data) < MAX_TEXT:
        unit = mem.bytes(at + len(data), 2)
        if unit == b"\0\0":
            break
        data += unit
    return data.decode("utf-16le", "replace")


class Panes:
    """The panes of one screen, found by name and remembered. The heap is
    searched again when they are gone, at most once every RESCAN polls."""

    RESCAN = 20

    def __init__(self, names):
        self.names = names
        self.found = {}
        self.wait = 0

    def ready(self, mem):
        """True if all of them are there now."""
        if len(self.found) == len(self.names) and all(
                is_pane(mem, a, n) for n, a in self.found.items()):
            return True
        self.found = {}
        if self.wait:
            self.wait -= 1
            return False
        self.wait = self.RESCAN
        self.found = find(mem, self.names)
        return len(self.found) == len(self.names)

    def __getitem__(self, name):
        return self.found[name]
