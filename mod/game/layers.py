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


class Texts:
    """Reads all showing texts. Which text boxes a screen has is remembered
    and looked up again when its layout changes, and now and then."""

    AGAIN = 40      # polls

    def __init__(self):
        self.known = {}     # screen -> (layout, polls left, [(name, pane)])

    def boxes(self, mem, screen):
        layout = mem.u32(screen + panes.LAYOUT)
        known = self.known.get(screen)
        if known and known[0] == layout and known[1] > 0:
            self.known[screen] = (layout, known[1] - 1, known[2])
            return known[2]
        boxes = [(name, pane) for name, pane in panes.tree(mem, screen).items()
                 if mem.u32(pane) == panes.TEXT_BOX]
        # screens don't all get looked up on the same poll
        self.known[screen] = (layout, self.AGAIN + len(self.known) % 20, boxes)
        return boxes

    def read(self, mem):
        """{(screen, box name): words} of every text that shows: top screen
        first, from top to bottom, left to right."""
        out = []
        on = screens(mem)
        self.known = {s: k for s, k in self.known.items() if s in on}
        for screen in on:
            display = mem.u8(screen + DISPLAY)
            for name, pane in self.boxes(mem, screen):
                words = panes.text(mem, pane)
                if words and shows(mem, pane) and in_view(mem, pane, display):
                    x, y = place(mem, pane)
                    out.append(((display, -round(y / ROW), x, (screen, name)), words))
        return {key[3]: words for key, words in sorted(out)}


class Layouts:
    """Finds the screen that has certain panes by name (a shared layout, such
    as the Yes/No box, can belong to different screens). Each screen's panes
    are remembered and looked up again when its layout changes, and now and
    then."""

    AGAIN = 40      # polls

    def __init__(self):
        self.known = {}     # screen -> (layout, polls left, {name: pane})

    def tree(self, mem, screen, names=()):
        layout = mem.u32(screen + panes.LAYOUT)
        known = self.known.get(screen)
        if (known and known[0] == layout and known[1] > 0
                and all(panes.named(mem, known[2][n], n) for n in names if n in known[2])):
            self.known[screen] = (layout, known[1] - 1, known[2])
            return known[2]
        found = panes.tree(mem, screen)
        if found:           # empty: being built; look again next time
            self.known[screen] = (layout, self.AGAIN + len(self.known) % 20, found)
        return found

    def find(self, mem, names):
        """(screen, {name: pane}) of the first screen drawn whose layout has
        all these panes, or (None, {})."""
        on = screens(mem)
        self.known = {s: k for s, k in self.known.items() if s in on}
        for screen in on:
            found = self.tree(mem, screen, names)
            if all(name in found for name in names):
                return screen, found
        return None, {}

    def visible(self, mem, screen, pane):
        """Does this pane of the screen show, within the screen?"""
        return shows(mem, pane) and in_view(mem, pane, mem.u8(screen + DISPLAY))


_view_texts = Texts()


def view(mem, ctx, args):
    """The dev server's "texts" view: every text showing, top screen first,
    as the screens read them: the screen object, the text box, the words.
    `dev view texts`."""
    found = _view_texts.read(mem)
    lines = ["%08X %s: %s" % (screen, name, words) for (screen, name), words in found.items()]
    return "\n".join(lines) if lines else "no texts showing"
