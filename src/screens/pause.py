"""The pause menu: its title and the item under the cursor, the game's words.
The screen object says how many items there are and where the cursor is
(from the game's code; the menu is always loaded, and off screen while
closed)."""

import system
from verticalblank.memory import Settled
from verticalblank.screen import Screen

from game import layers, panes

POINTER, KIND = system.VERSION.PAUSE, system.VERSION.PAUSE_KIND
COUNT, CURSOR, CHOSEN = 0x5C, 0x60, 0x64    # in the screen object; an item was just chosen
ANIMATIONS, OPEN, RUNS = 0x10, 0, 0x14      # its animations, the one that opens it, is that one on
TITLE, ITEM = "T_top_00", "T_pause_%02d"
MOST = 8


def is_open(mem, screen):
    """Did the game open the menu, and not close it yet? Its words and its
    cursor are set in the same step (00280CD8), before it slides in."""
    opening = mem.u32(mem.u32(screen + ANIMATIONS) + 4 * OPEN)
    return bool(mem.u8(opening + RUNS))


def closing(mem, screen):
    """Is the menu on its way out? It can still be seen then, but takes no
    buttons any more (0018EE78)."""
    return bool(mem.u8(screen + CHOSEN)) or not is_open(mem, screen)


class Pause(Screen):
    name = "pause menu"
    overlay = True      # a box over the screen: the general reader keeps what it said

    def __init__(self):
        self.settled = Settled()
        self.last = None

    def boxes(self, mem):
        """Its boxes, if the menu is up: open, or closed and still in view."""
        screen = mem.pointer(POINTER)
        if not screen or mem.u32(screen) != KIND or not mem.u8(screen + layers.ON):
            return None, {}
        found = panes.tree(mem, screen)
        first = found.get(ITEM % 0)
        up = first and (is_open(mem, screen) or layers.shows(mem, first)
                        and layers.in_view(mem, first, mem.u8(screen + layers.DISPLAY)))
        return (screen, found) if up else (None, {})

    def detect(self, mem):
        return self.boxes(mem)[0] is not None

    def on_enter(self, ctx):
        self.settled.reset()
        self.last = None

    def update(self, mem, ctx):
        screen, found = self.boxes(mem)
        if screen is None or closing(mem, screen):
            return
        cursor, count = mem.u32(screen + CURSOR), mem.u32(screen + COUNT)
        if not cursor < count <= MOST or ITEM % cursor not in found:
            return
        cursor = self.settled.update(cursor)
        if cursor is None or cursor == self.last:
            return
        parts = []
        if self.last is None and TITLE in found:
            parts.append(panes.text(mem, found[TITLE]))
        parts.append(panes.text(mem, found[ITEM % cursor]))
        parts += ctx.position(cursor + 1, count)
        self.last = cursor
        ctx.announce([p for p in parts if p], "PAUSE cursor %d: {}" % cursor)
