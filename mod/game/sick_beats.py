"""Sick Beats (scene 40 hex): where each virus laughs, a beat before it
must be hit, and the laugh itself. No sound here. docs/memory-map.md, "Sick
Beats".

A beat before each press the virus laughs: its picture switches to VirusUp0,
1 or 2, and the game waits for the direction of its place. Its colour is also
the hits it still takes: 0 blue, 1 pink, 2 black, below zero gone.

The laugh is a small score in a sound file: an instrument, a note, and moves
to the left and right. The game reads it when the laugh starts, so a side and
a note written there before count from its first moment. The game loads the
file again for each game, so nothing stays changed."""

import system
from game import sound, tickflow

KIND = system.VERSION.SICK_BEATS_SCENE
VIRUSES, COUNT = 0xA4, 8        # in the scene: a pointer to each
PICTURE, COLOUR, PLACE = 0x04, 0x18, 0x1C       # in a virus
ANIMATION = 0x0E        # in the picture: which animation plays (u16), in the order of virus.bccad
LAUGH = (3, 4, 5)       # VirusUp0, 1, 2
RIGHT, UP, LEFT, DOWN = 1, 2, 3, 4
GONE = 0x80000000       # the colour from here on: below zero

VIRUS_NUMBER = 0x10C    # in the runner of a virus's script: which virus (u16)
LAUGH_STEP = 0x103      # the instruction that makes it laugh

SCORES = system.VERSION.LAUGH_SCORES


def viruses(mem, scene):
    """Each virus, in their order in the scene: (place, its animation), or
    None for one not in use (or not readable)."""
    out = []
    for i in range(COUNT):
        virus = mem.follow(scene + VIRUSES + 4 * i, 0)
        picture = virus is not None and mem.follow(virus + PICTURE, 0)
        if not picture or mem.u32(virus + COLOUR) >= GONE:
            out.append(None)
        else:
            out.append((mem.u8(virus + PLACE), mem.u16(picture + ANIMATION)))
    return out


def next_laugh(mem, scene):
    """The place of the virus that laughs next: of those whose script comes to
    the laugh after its wait, the one that waits shortest. None if none does."""
    waiting = []
    for runner in tickflow.running(mem, system.VERSION.VIRUS_SCRIPT):
        number = mem.u16(runner + VIRUS_NUMBER)
        if number < COUNT and LAUGH_STEP in tickflow.next_steps(mem, runner):
            virus = mem.u32(scene + VIRUSES + 4 * number)
            if mem.u32(virus + COLOUR) < GONE:
                waiting.append((tickflow.wait(mem, runner), mem.u8(virus + PLACE)))
    return min(waiting)[1] if waiting else None


def original(note):
    """How the game's own score of a laugh starts: instrument 7, the note, and
    the first move of a sway around the middle."""
    return bytes([0xC7, 0, 0x81, 7, note, 0x64, 0x18, 0x80, 6, 0xC0, 0x28, 0x80])


def turned(note, side):
    """The laugh from one side, just as long. The side is set before the note
    and never after it: the score may change for the next virus while a laugh
    still plays."""
    return bytes([0xC7, 0, 0xC0, side, 0x81, 7, note, 0x64, 0x18, 0x80, 0x18, 0xFF])


def is_laugh(score, note):
    """Is this the score of the laugh, the game's own or a turned one (whose
    side and note are its bytes 3 and 6)?"""
    return score in (original(note), turned(score[6], score[3]))


def score_writes(mem, side, steps):
    """[(address, bytes)] to write so that the next laugh comes from side (0
    left, 127 right), that many half steps higher. Empty when it is so
    already, None if the laugh isn't where it should be."""
    out = []
    start = sound.file(mem, system.VERSION.LAUGH_FILE)
    if not start:
        return None
    for offset, note in SCORES.items():
        wanted = turned(note + steps, side)
        now = mem.bytes(start + offset, len(wanted))
        if not is_laugh(now, note):
            return None
        if now != wanted:
            out.append((start + offset, wanted))
    return out
