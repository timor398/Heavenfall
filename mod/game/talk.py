"""The talk box: story talks, one line at a time (docs/memory-map.md, "The
talk box"). Where a skip may jump to. No speech here.

A talk is named by a label ("map_stage_gr05_intro"); its lines are the game
texts label_00, label_01... Some lines carry commands the game runs as the
line comes in (pay coins, a question, a notice); a skip never jumps over
those, it goes to them so they still run."""

import struct
from collections import namedtuple

import system
from game import messages, panes
from game.language import LANGUAGE

BOX = system.VERSION.TALK_BOX
STEP, LABEL, LINES, SHOWN, PAUSED = 0x04, 0x18, 0x44, 0x48, 0x5A
PANE = 0x08     # the text box it types into (every talk, its maker 00242E3C): T_window
                # for story talks, campaignT for the Perfect Campaign notice
TYPES, TYPED = 0x4C, 0x58       # does it type its lines; letters typed so far
NAME = "T_name"                 # the box with who speaks, beside the line
LINE_SHOWN, A_HELD = 3, 4       # steps where a line is on screen
ASKS = 7                        # the same, for a line that ends in a choice; its answers come once it is typed
BETWEEN = {1, 2, 6}             # the box opens, the next line comes, the box closes
Line = namedtuple("Line", "key pane box words")     # key: tells this line from any other
CODE = 0x0E


def harmless(group, kind):
    """Commands that only change the look or the sound: colour and size (group
    0), a number or name put in (1), the speaker's face and pose (2: 3, 4),
    the towers on the map waking up in Tibby's talk with his mother (2: 8),
    the box's style, pauses, the voice and the talk's music (3; the game list
    starts its own once a talk ends), variants of a line and credits (4). The
    rest of group 2 acts on the game."""
    return group in (0, 1, 3, 4) or (group, kind) in ((2, 3), (2, 4), (2, 8))


def commands(words):
    """(group, kind) of each command in a line's UTF-16 bytes."""
    units = struct.unpack("<%dH" % (len(words) // 2), words[:len(words) // 2 * 2])
    found, i = [], 0
    while i < len(units):
        if units[i] == CODE and i + 3 < len(units):
            found.append((units[i + 1], units[i + 2]))
            i += 4 + (units[i + 3] + 1) // 2
        else:
            i += 1
    return found


def box(mem, steps=(LINE_SHOWN, A_HELD)):
    """The talk box's address while one of its lines is on screen, else None.
    A line that asks is left out, because a skip can't pass it."""
    at = mem.pointer(BOX)
    if at and mem.u8(at + STEP) in steps and not mem.u8(at + PAUSED):
        return at
    return None


def is_open(mem):
    """Is there a talk box, also between two lines and while it asks to choose?"""
    return mem.pointer(BOX) is not None


def text_box(mem, at):
    """The text box a talk types into, or None."""
    pane = mem.pointer(at + PANE)
    return pane if pane and panes.is_pane(mem, pane) else None


def going_on(mem):
    """Is a line on screen, on its way, or the box closing? Between the lines
    of a cutscene the answer is no: other texts come there."""
    at = mem.pointer(BOX)
    if at is None or mem.u8(at + PAUSED) or text_box(mem, at) is None:
        return False
    step = mem.u8(at + STEP)
    return step in (LINE_SHOWN, A_HELD, ASKS) or step in BETWEEN and not in_cutscene(mem, at)


def line(mem):
    """The Line on screen, None while there is none. The game writes the whole
    line with its first letter, and hides what isn't typed yet (003572CC)."""
    at = box(mem, (LINE_SHOWN, A_HELD, ASKS))
    pane = text_box(mem, at) if at else None
    if pane is None or mem.u8(at + TYPES) == 1 and not mem.uint(at + TYPED, 2):
        return None
    words = panes.text(mem, pane)
    if not words:
        return None
    return Line((at, label(mem, at), mem.u32(at + SHOWN)), pane, panes.name(mem, pane), words)


def boxes(mem):
    """The names of the boxes with someone's line and name. None for the
    practice of a rhythm game: its script uses this box too, but writes the
    lines itself and never starts the printer."""
    at = mem.pointer(BOX)
    pane = text_box(mem, at) if at else None
    if pane is None or mem.u8(at + PAUSED) and mem.u8(at + STEP) not in (LINE_SHOWN, A_HELD):
        return set()
    return {NAME, panes.name(mem, pane)}


def label(mem, at):
    return mem.bytes(at + LABEL, 0x21).split(b"\0")[0].decode("ascii", "replace")


END = "end"
CUTSCENE = "map_demo_"      # the game's own name for talks run by a cutscene's script


def in_cutscene(mem, at):
    """Is this talk run by a cutscene, like the endings? Its script shows the
    lines itself, without A, and the game crashes when the box is ended under
    it."""
    return label(mem, at).startswith(CUTSCENE)


def skip_target(mem, at):
    """Where a skip goes: the first line ahead with a command that acts (its
    number), or END when none is ahead: the talk ends. None when the game
    file doesn't have a line."""
    name = label(mem, at)
    lines, shown = mem.u32(at + LINES), mem.u32(at + SHOWN)
    language = LANGUAGE.now(mem) or "EN"
    for n in range(shown, lines):
        words = messages.by_label(language, "%s_%02d" % (name, n))
        if words is None:
            return None
        if not all(harmless(*c) for c in commands(words)):
            return n
    return END


def skip_writes(at, target, lines):
    """(address, bytes) to write for a skip: the count of lines shown, and A
    just let go. The game then brings the target line itself (00357A50), with
    what it does; at END, with every line shown, it ends the talk (its jingle,
    what comes after)."""
    shown = lines if target == END else target
    return [(at + SHOWN, shown.to_bytes(4, "little")), (at + STEP, bytes([A_HELD]))]
