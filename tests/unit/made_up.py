"""Made-up game memory for the tests: only what the mod reads, laid out as the
game does. It needs the game file, for the game's own tables."""

import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    import system
    from game import layers, medals, panes
    from verticalblank import systems
    from verticalblank.memory import LiveMemory
    V = system.VERSION

DATA, HEAP, LINEAR = 0x540000, 0x8000000, 0x30000000
HOLDER, SCENE, A, B, C, SAVE = (HEAP + 0x1000 * n for n in range(6))
JUDGES = HEAP + 0x17000


class Memory:
    """The parts of the game's memory a test changes as it goes. The current
    scene is of this kind."""

    def __init__(self, kind):
        # the game's own tables: its data as the game file has it, after the code
        game = system.SYSTEM
        start, data = game.regions["data"][0], game.code[game.rom_size:]
        self.base = game.rom().pieces + [(start, data)]
        self.data, self.heap = bytearray(0x10000), bytearray(0x18000)
        self.linear = bytearray(0x10000)
        known = data[DATA - start:DATA - start + len(self.data)]
        self.data[:len(known)] = known
        self.put((V.CURRENT_SCENE, HOLDER), (HOLDER + 4, SCENE), (SCENE, kind), (V.SAVE, SAVE),
                 (V.JUDGES, JUDGES), (V.STAR_MARK, 9000))
        self.put((JUDGES + medals.STAR_AT, 7), size=1)

    def put(self, *pairs, size=4):
        for addr, value in pairs:
            self.put_bytes(addr, value.to_bytes(size, "little"))

    def put_bytes(self, addr, value):
        area, start = next((area, start) for area, start in (
            (self.linear, LINEAR), (self.heap, HEAP), (self.data, DATA)) if addr >= start)
        area[addr - start:addr - start + len(value)] = value

    def now(self):
        pieces = [(DATA, bytes(self.data)), (HEAP, bytes(self.heap)), (LINEAR, bytes(self.linear))]
        return LiveMemory(systems.RomFile(pieces + self.base).read)

    def screens(self, *screens):
        """Draw these screens, each (display, [box]) from box(). Returns where
        each is; put 0 at its layers.ON to take it away."""
        holder, last, out = LINEAR + 0x100, 0, []
        self.put((V.LAYERS, holder))
        for n, (display, boxes) in enumerate(screens):
            screen = LINEAR + 0x1000 * (n + 1)
            layout, root = screen + 0x80, screen + 0x100
            self.put((screen + layers.PREVIOUS, last), (screen + layers.DISPLAY, display),
                     (screen + panes.LAYOUT, layout), (layout + panes.ROOT, root))
            self.put((screen + layers.ON, 1), size=1)
            self.pane(root, dict(box("RootPane", ""), text=None), 0)
            links = [root + panes.CHILDREN]
            for i, each in enumerate(boxes):
                pane = root + 0x200 * (i + 1)
                self.pane(pane, each, root)
                links.append(pane + 4)
            for link, following in zip(links, links[1:] + links[:1]):
                self.put((link, following))         # the last one leads back to the parent
            last = screen
            out.append(screen)
        self.put((holder + layers.LISTS[0], last))
        return out

    def pane(self, at, each, parent):
        x, y = each["place"]
        self.put((at, V.RODATA.start if each["text"] is None else V.TEXT_BOX), (at + layers.PARENT, parent),
                 (at + panes.CHILDREN, at + panes.CHILDREN), (at + panes.TEXT, at + 0x100))
        self.put_bytes(at + layers.SIZE, struct.pack("<2f", 40, 20))
        self.put_bytes(at + layers.FLAGS, bytes((each["shown"], 255)))
        self.put_bytes(at + layers.MATRIX, struct.pack("<8f", each["scale"], 0, 0, x, 0, each["scale"], 0, y))
        self.put_bytes(at + panes.NAME, each["name"].encode("latin-1"))
        self.put_bytes(at + 0x100, (each["text"] or "").encode("utf-16-le") + b"\0\0")


def box(name, text, place=(0, 0), shown=True, scale=1.0):
    """A text box of a screen."""
    return {"name": name, "text": text, "place": place, "shown": shown, "scale": scale}
