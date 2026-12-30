"""The game's own sounds: having it play one or stop its songs, and where its
sound files are (docs/memory-map.md, "Touch buttons", "Sound files" and
"Sounds playing"). No speech here.

The game's sound player keeps a list of sounds that wait for their moment, and
every frame it plays those whose time has come (001158C0). A free place in it
holds the game's defaults already (no wait, normal volume and pitch), so a
sound's number and "in use" are all it takes: it plays on the next frame."""

import struct

import system

WAITING, SIZE, PLACES = 0xD4, 0x34, 32      # in the player: the list, and how long it is
IN_USE, NUMBER = 0, 4                       # in a place of the list
NONE = 0xFFFFFFFF                           # the game's number for no sound
LAST, MUSIC = 0x7C, 0x100   # what plays: the last sound started (in the player), the music (a pointer in the script manager)
PLAYING, SLIDE = 4, 0xB8    # in either: a pointer to the sound itself; in that its volume: from, to, how many frames, frames gone
ENDS, FRAMES_LEFT = 0x9A, 0xA4     # in the sound itself: does the game stop it by itself, and after how many frames (001304F4)
FILES = 0x6C        # in the player: a pointer to how many sound files there are, then a pointer to each


def play_writes(mem, number):
    """[(address, bytes)] to write, in this order, so that the game plays the
    sound. None if every place in the list is taken."""
    first = mem.u32(system.VERSION.SOUND_PLAYER) + WAITING
    for place in range(first, first + SIZE * PLACES, SIZE):
        if not mem.u8(place + IN_USE):
            return [(place + NUMBER, number.to_bytes(4, "little")), (place + IN_USE, b"\x01")]
    return None


def stop_writes(mem, frames):
    """[(address, bytes)] to write, in this order, so that the last sound
    started and the music fade out and the game then stops them: with the
    volume slide and the count of frames left that it has in every sound."""
    handles = (mem.u32(system.VERSION.SOUND_PLAYER) + LAST, mem.pointer(mem.u32(system.VERSION.SCRIPT_MANAGER) + MUSIC))
    out = []
    for handle in handles:
        playing = handle and mem.pointer(handle + PLAYING)      # None: nothing plays there
        if playing:
            start, to, length, gone = struct.unpack("<2f2I", mem.bytes(playing + SLIDE, 16))
            now = start + (to - start) * gone / length if gone < length else to
            out += [(playing + SLIDE, struct.pack("<2f2I", now, 0, frames, 0)),
                    (playing + FRAMES_LEFT, frames.to_bytes(4, "little")), (playing + ENDS, b"\x01")]
    return out


def file(mem, number):
    """Where the sound file with this number is in memory, 0 while the game
    hasn't loaded it."""
    return mem.u32(mem.u32(mem.u32(system.VERSION.SOUND_PLAYER) + FILES) + 4 + 4 * number)
