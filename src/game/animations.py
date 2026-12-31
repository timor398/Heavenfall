"""The animations of a screen (docs/memory-map.md, "Animations"): which are
playing and how far. The game hides and moves its texts with them. No speech
here."""

import struct

from game import layers

LIST, COUNT = 0x10, 0x40                # in a screen object
FRAME, ON, SPEED = 0x10, 0x14, 0x24     # in an animation
MOST = 64       # more is no list: the screen is being built


def attached(mem, screen):
    """[(number, address)] of the screen's animations that are on; they keep
    their last picture when they have ended."""
    first, count = mem.pointer(screen + LIST), mem.u32(screen + COUNT)
    if first is None or count > MOST:
        return []
    found = [(n, mem.pointer(first + 4 * n)) for n in range(count)]
    return [(n, at) for n, at in found if at and mem.u8(at + ON)]


def is_on(mem, screen, number):
    """The same for one of them, without going through the whole list."""
    first = mem.pointer(screen + LIST)
    if first is None or not number < mem.u32(screen + COUNT) <= MOST:
        return False
    at = mem.pointer(first + 4 * number)
    return at is not None and mem.u8(at + ON) != 0


def frame(mem, screen, number):
    """How far one of them is, which for a picture that never moves is which
    picture it shows; None if the screen has no such animation."""
    first = mem.pointer(screen + LIST)
    at = mem.pointer(first + 4 * number) if first is not None and number < mem.u32(screen + COUNT) <= MOST else None
    return None if at is None else struct.unpack("<f", mem.bytes(at + FRAME, 4))[0]


def playing(mem, screen):
    """{number: frame} of the animations that move now; none on a screen that
    isn't drawn any more."""
    if screen not in layers.screens(mem):
        return {}
    out = {}
    for number, at in attached(mem, screen):
        if struct.unpack("<f", mem.bytes(at + SPEED, 4))[0]:
            out[number] = struct.unpack("<f", mem.bytes(at + FRAME, 4))[0]
    return out


class Hidden:
    """For a text that went off. An animation that was playing then may bring
    it back, as with a banner that blinks: until each of them has stopped, or
    came round to the same place with the text still off."""

    def __init__(self, mem, screen):
        self.screen = screen
        self.left = {n: [frame, frame, False] for n, frame in playing(mem, screen).items()}
        # number -> [frame it went off at, frame last seen, started again since]

    def for_good(self, mem):
        now = playing(mem, self.screen) if self.left else {}
        for number, (began, last, again) in list(self.left.items()):
            frame = now.get(number)
            if frame is None or again and frame >= began:
                del self.left[number]
            else:
                self.left[number][1:] = [frame, again or frame < last]
        return not self.left
