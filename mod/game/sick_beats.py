"""Sick Beats (scene 40 hex): where each virus laughs, a beat before it
must be hit, and the laugh itself. No sound here. docs/memory-map.md, "Sick
Beats".

A beat before each press the virus laughs: its picture switches to VirusUp0,
1 or 2, and the game waits for the direction of its place. Its colour is also
the hits it still takes: 0 blue, 1 pink, 2 black, below zero gone.

The laugh is a small score in a sound file, which the game reads anew for
each laugh. Up to four viruses laugh at the same moment in the endless game,
so the score written here has four turns (a side and half steps), and each
laugh takes the one after the last laugh's. A variable of the game's sound
scores counts them. The game loads the file again for each game, so nothing
stays changed."""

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

# The game's own score: chance picks one of two notes, each swaying around the middle.
ORIGINAL = bytes.fromhex(
    "a0f0800000000001 f090000000 a28900079e f090000001 a2890007b4"
    "c70081073b6418 8006c028 8006c058 8006c040 8006ff"
    "c7008107396418 8006c028 8006c058 8006c040 8006ff")
TURNS = 4                   # how many laughs the score knows the turn of
MIDDLE = (64, 0)            # a turn: side (0 left, 64 middle, 127 right), half steps higher
VARIABLE = 29               # counts the laughs; only See-Saw's scores use it too, and they set it first
COUNTER = system.VERSION.SCORE_VARIABLES + 2 * (VARIABLE - 16)
# In the score: where the side and the half steps of each turn are.
PLACES = [(11, 13)] + [(21 + 11 * n, 24 + 11 * n) for n in range(TURNS - 1)]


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


def next_laughs(mem, scene):
    """The places of the viruses that laugh next, the soonest first: those
    whose script comes to the laugh after its wait."""
    waiting = []
    for runner in tickflow.running(mem, system.VERSION.VIRUS_SCRIPT):
        number = mem.u16(runner + VIRUS_NUMBER)
        if number < COUNT and LAUGH_STEP in tickflow.next_steps(mem, runner):
            virus = mem.u32(scene + VIRUSES + 4 * number)
            if mem.u32(virus + COLOUR) < GONE:
                waiting.append((tickflow.wait(mem, runner), mem.u8(virus + PLACE)))
    return [place for _wait, place in sorted(waiting)[:TURNS]]


def next_turn(mem):
    """Which turn of the score the next laugh takes. The score counts up
    before it looks."""
    return (mem.u16(COUNTER) + 1) % TURNS


def score(turns):
    """The score of the laugh with these turns, as the game reads it."""
    def side_and_steps(side, steps, only_if=b""):
        return only_if + bytes([0xC0, side]) + only_if + bytes([0xC3, steps & 0xFF])
    out = bytes([0xF0, 0x81, VARIABLE, 0, 1])               # count this laugh
    out += bytes([0xF0, 0x87, VARIABLE, 0, TURNS - 1])      # 0 again after the last turn
    out += side_and_steps(*turns[0])
    for number in range(1, TURNS):
        out += bytes([0xF0, 0x90, VARIABLE, 0, number]) + side_and_steps(*turns[number], only_if=b"\xA2")
    # Half of the laughs are two half steps lower, as in the game's own score: is the track's
    # first variable, -1 at the start, the same as -1 or 0 by chance? Then bend down.
    out += bytes([0xA0, 0xF0, 0x90, 0x20, 0xFF, 0xFF, 0, 0, 0xA2, 0xC4, 0x80])
    # instrument 7, the note, its length, the end
    return out + bytes([0xC7, 0, 0x81, 7, 0x3B, 0x64, 0x18, 0x80, 0x18, 0xFF])


def turns_in(data):
    """The turns in a score of the laugh, None if it is another score."""
    turns = [(data[side], (data[steps] ^ 0x80) - 0x80) for side, steps in PLACES]
    return turns if data == score(turns) else None


def middle_writes(mem):
    """What to write so that every laugh sounds as the game's own. Empty when
    no laugh was turned."""
    start = sound.file(mem, system.VERSION.LAUGH_FILE)
    middle = [MIDDLE] * TURNS
    if not start or turns_in(mem.bytes(start + system.VERSION.LAUGH_SCORE, len(score(middle)))) is None:
        return []
    return score_writes(mem, 0, middle)


def score_writes(mem, first, turns):
    """[(address, bytes)] to write so that the turns are taken from number
    first on, one by each laugh. A turn of None is left as it is. Empty when
    all is so already, None if the laugh isn't where it should be."""
    start = sound.file(mem, system.VERSION.LAUGH_FILE)
    if not start:
        return None
    start += system.VERSION.LAUGH_SCORE
    fresh = mem.bytes(start, len(ORIGINAL)) == ORIGINAL
    now = [MIDDLE] * TURNS if fresh else turns_in(mem.bytes(start, len(score([MIDDLE] * TURNS))))
    if now is None:
        return None
    wanted = list(now)
    for i, turn in enumerate(turns):
        if turn is not None:
            wanted[(first + i) % TURNS] = turn
    data = score(wanted)
    if fresh:
        return [(start, data)]
    return [(start + side, data[side:steps + 1])
            for (side, steps), old, new in zip(PLACES, now, wanted) if old != new]
