"""The talk box: story talks, one line at a time (docs/memory-map.md, "The
talk box"). Where a skip may jump to. No speech here.

A talk is named by a label ("map_stage_gr05_intro"); its lines are the game
texts label_00, label_01... Some lines carry commands the game runs as the
line is typed (pay coins, a question, a notice); a skip never jumps over
those, it stops on them so they still run."""

import struct

import system
from game import messages
from game.language import LANGUAGE

BOX = system.VERSION.TALK_BOX
STEP, LABEL, LINES, SHOWN, PAUSED = 0x04, 0x18, 0x44, 0x48, 0x5A
PANE = 0x08     # the text box it types into (every talk, its maker 00242E3C): T_window
                # for story talks, campaignT for the Perfect Campaign notice
LINE_SHOWN, A_HELD = 3, 4       # steps where a line is on screen
CODE = 0x0E


def harmless(group, kind):
    """Commands that only change the look: colour and size (group 0), a
    number or name put in (1), the speaker's face and pose (2: 3, 4), the
    box's style, pauses, the speaker's voice and the talk's music (group 3:
    the game list starts its own music once a talk ends, the user,
    2026-11-28), and group 4 (variants of a line, credits). The rest of
    group 2 acts on the game."""
    return group in (0, 1, 3, 4) or (group, kind) in ((2, 3), (2, 4))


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


def box(mem):
    """The talk box's address while one of its lines is on screen, else None."""
    at = mem.pointer(BOX)
    if at and mem.u8(at + STEP) in (LINE_SHOWN, A_HELD) and not mem.u8(at + PAUSED):
        return at
    return None


def box_name(mem):
    """The name of the text box a talk is typing into while one of its lines
    is on screen, else None."""
    from game import panes
    at = box(mem)
    pane = at and mem.pointer(at + PANE)
    return panes.name(mem, pane) if pane else None


def label(mem, at):
    return mem.bytes(at + LABEL, 0x21).split(b"\0")[0].decode("ascii", "replace")


END = "end"
CUTSCENE = "map_demo_"      # the game's own name for talks run by a cutscene's script


def in_cutscene(mem, at):
    """Is this talk run by a cutscene (the endings: map_demo_LED...)? Its
    script (Tickflow, label in the script data at 00406084) shows the lines
    in time itself, without A; ending the box under it crashed the game
    (Lush ending, "It's time for us to say good-bye", 2026-11-28)."""
    return label(mem, at).startswith(CUTSCENE)


def skip_target(mem, at):
    """Where a skip goes: the first line ahead with a command that acts (its
    number), or END when none is ahead: the talk ends. None when there is
    nothing to skip (that line is next, or a line the game file doesn't
    have). Every talk can be skipped, the opening too (the user, 2026-11-28:
    its 41 lines carry no command that acts)."""
    name = label(mem, at)
    lines, shown = mem.u32(at + LINES), mem.u32(at + SHOWN)
    language = LANGUAGE.now(mem) or "EN"
    for n in range(shown, lines):
        words = messages.by_label(language, "%s_%02d" % (name, n))
        if words is None:
            return None
        if not all(harmless(*c) for c in commands(words)):
            return n if n > shown else None
    return END


def skip_writes(at, target, lines):
    """(address, bytes) to write for a skip. To a line: the count of lines
    shown, so that line comes next on A, through the game's own way (the
    line before it shows at once). END: every line shown and A just let go;
    the game then ends the talk itself (its jingle, what comes after)."""
    if target == END:
        return [(at + SHOWN, lines.to_bytes(4, "little")), (at + STEP, bytes([A_HELD]))]
    return [(at + SHOWN, target.to_bytes(4, "little"))]
