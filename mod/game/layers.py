"""Everything the game is showing: its own lists of screen objects, which of
them are on, and the text boxes that show on those. No speech here."""

import struct

import system
from game import panes

SYSTEM_OBJECT = system.VERSION.LAYERS
LISTS = (0xF4, 0xF8, 0xFC, 0x100)   # last screen object of each list
PREVIOUS, DISPLAY, ON = 0x04, 0x30, 0x38    # in a screen object (display 1: top)
PARENT, SIZE, FLAGS, MATRIX = 0x0C, 0x3C, 0x44, 0x48    # in a pane
HALF_WIDTH, HALF_HEIGHT = {1: 200, 2: 160}, 120
ROW = 12                            # texts this close in height are one row
MAX_SCREENS, MAX_DEPTH = 200, 32


def screens(mem):
    """The screen objects that are on, first to last."""
    holder = mem.pointer(SYSTEM_OBJECT)
    found = []
    for at in LISTS if holder else ():
        chain = []
        screen = mem.pointer(holder + at)
        while screen and len(chain) < MAX_SCREENS:
            if mem.u8(screen + ON):
                chain.append(screen)
            screen = mem.pointer(screen + PREVIOUS)
        found += reversed(chain)
    return found


def shows(mem, pane):
    """Is the pane on, with all its parents, and not faded out?"""
    for _ in range(MAX_DEPTH):
        flags, opacity = mem.bytes(pane + FLAGS, 2)
        if not flags & 1 or not opacity:
            return False
        pane = mem.u32(pane + PARENT)
        if not pane:
            return True
    return False


def place(mem, pane):
    """(x, y) of the pane on its screen; 0, 0 is the middle, y goes up."""
    m = struct.unpack("<8f", mem.bytes(pane + MATRIX, 32))
    return m[3], m[7]


def in_view(mem, pane, display):
    """Is the pane within its screen, and not shrunk to nothing? (The pause
    menu waits that way while the game runs.)"""
    m = struct.unpack("<8f", mem.bytes(pane + MATRIX, 32))
    if abs(m[0] * m[5] - m[1] * m[4]) < 0.0025:
        return False
    width, height = struct.unpack("<2f", mem.bytes(pane + SIZE, 8))
    return (abs(m[3]) - width / 2 < HALF_WIDTH.get(display, 200)
            and abs(m[7]) - height / 2 < HALF_HEIGHT)


class Trees:
    """Each screen's panes, remembered: read again when its layout changes,
    and now and then. One for all readers, so that a screen that opens is
    read once and not by each of them."""

    AGAIN = 120     # polls (2 s)

    def __init__(self):
        self.source = self.mem = None
        self.known = {}     # screen -> [layout, polls left, {name: pane}, [(name, pane) of the text boxes]]

    def get(self, mem, screen, names=()):
        """({name: pane}, [(name, pane)] of the text boxes). names: panes that
        must still be there under their name, else it is read again."""
        if mem.read != self.source:         # another game or memory copy
            self.source, self.known = mem.read, {}
        if mem is not self.mem:             # a new poll
            self.mem = mem
            for known in self.known.values():
                known[1] -= 1
        layout = mem.u32(screen + panes.LAYOUT)
        known = self.known.get(screen)
        if (known and known[0] == layout and known[1] > 0
                and all(panes.named(mem, known[2][n], n) for n in names if n in known[2])):
            return known[2], known[3]
        nodes = panes.nodes(mem, screen)
        found = panes.by_name(nodes)
        kinds = {pane: kind for _name, pane, kind in nodes}
        boxes = [(name, pane) for name, pane in found.items() if kinds[pane] == panes.TEXT_BOX]
        if found:           # empty: being built; look again next time
            # screens don't all get looked up on the same poll
            self.known[screen] = [layout, self.AGAIN + len(self.known) % 20, found, boxes]
        else:
            self.known.pop(screen, None)
        return found, boxes

    def only(self, on):
        """Forget the screens that are not on any more."""
        self.known = {s: k for s, k in self.known.items() if s in on}


TREES = Trees()


class Texts:
    """Reads all showing texts."""

    def read(self, mem):
        """{(screen, box name): words} of every text that shows: top screen
        first, from top to bottom, left to right."""
        out = []
        on = screens(mem)
        TREES.only(on)
        for screen in on:
            display = mem.u8(screen + DISPLAY)
            for name, pane in TREES.get(mem, screen)[1]:
                words = panes.text(mem, pane)
                if words and shows(mem, pane) and in_view(mem, pane, display):
                    x, y = place(mem, pane)
                    out.append(((display, -round(y / ROW), x, (screen, name)), words))
        return {key[3]: words for key, words in sorted(out)}


def box_words(mem, names):
    """{box name: words} of these boxes on the screens that are on, also of
    those that don't show at this moment, because their page still slides."""
    on = screens(mem)
    TREES.only(on)
    found = {name: panes.text(mem, pane) for screen in on
             for name, pane in TREES.get(mem, screen, names)[1] if name in names}
    return {name: found[name] for name in names if found.get(name)}


def beside(mem, pane, name):
    """The words of the box with this name on the same screen as this text
    box, "" if it isn't there or doesn't show."""
    for screen in screens(mem):
        found, boxes = TREES.get(mem, screen, (name,))
        if any(box == pane for _name, box in boxes):
            box = found.get(name)
            return panes.text(mem, box) if box and shows(mem, box) else ""
    return ""


class Layouts:
    """Finds the screen that has certain panes by name (a shared layout, such
    as the Yes/No box, can belong to different screens)."""

    def find(self, mem, names):
        """(screen, {name: pane}) of the first screen drawn whose layout has
        all these panes, or (None, {})."""
        on = screens(mem)
        TREES.only(on)
        for screen in on:
            found = TREES.get(mem, screen, names)[0]
            if all(name in found for name in names):
                return screen, found
        return None, {}

    def visible(self, mem, screen, pane):
        """Does this pane of the screen show, within the screen?"""
        return shows(mem, pane) and in_view(mem, pane, mem.u8(screen + DISPLAY))


def view(mem, ctx, args):
    """The dev server's "texts" view: every text showing, top screen first,
    as the screens read them: the screen object, the text box, the words."""
    found = Texts().read(mem)
    lines = ["%08X %s: %s" % (screen, name, words) for (screen, name), words in found.items()]
    return "\n".join(lines) if lines else "no texts showing"
