"""The game's own sounds: having it play one, and where its sound files are
(docs/memory-map.md, "Touch buttons" and "Sound files"). No speech here.

The game's sound player keeps a list of sounds that wait for their moment, and
every frame it plays those whose time has come (001158C0). A free place in it
holds the game's defaults already (no wait, normal volume and pitch), so a
sound's number and "in use" are all it takes: it plays on the next frame."""

import system

WAITING, SIZE, PLACES = 0xD4, 0x34, 32      # in the player: the list, and how long it is
IN_USE, NUMBER = 0, 4                       # in a place of the list
NONE = 0xFFFFFFFF                           # the game's number for no sound
FILES = 0x6C        # in the player: a pointer to how many sound files there are, then a pointer to each


def play_writes(mem, number):
    """[(address, bytes)] to write, in this order, so that the game plays the
    sound. None if every place in the list is taken."""
    first = mem.u32(system.VERSION.SOUND_PLAYER) + WAITING
    for place in range(first, first + SIZE * PLACES, SIZE):
        if not mem.u8(place + IN_USE):
            return [(place + NUMBER, number.to_bytes(4, "little")), (place + IN_USE, b"\x01")]
    return None


def file(mem, number):
    """Where the sound file with this number is in memory, 0 while the game
    hasn't loaded it."""
    return mem.u32(mem.u32(mem.u32(system.VERSION.SOUND_PLAYER) + FILES) + 4 + 4 * number)
