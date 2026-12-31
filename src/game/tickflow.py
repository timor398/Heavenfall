"""The game's script runner (Tickflow, the language of its scripts: every
rhythm game and story scene is one; docs/resources.md). Where a script is,
and where it goes back to. No speech here. docs/memory-map.md, "Tickflow".

A runner object in the heap holds the script it runs now (its start, and the
position in 4-byte words) and the places to go back to, one per call made
(8 bytes each: start, position after the call)."""

import struct

import system
from game import heap

KINDS = system.VERSION.SCRIPT_RUNNERS
NOW_START, NOW_AT = 0x0C, 0x14
BACK, BACK_SLOTS = 0x68, 16
LESSON, LESSON_RETURN = system.VERSION.LESSON, system.VERSION.LESSON_RETURN
ENDINGS = system.VERSION.ENDINGS


MANAGER, RUNNING = system.VERSION.SCRIPT_MANAGER, 0x74      # in the manager: a pointer to the last runner (0028BB54)
BEFORE, MOST = 4, 64    # in a runner: a pointer to the one before it, 0 in the first; the most followed
WAIT = 0x18         # in a runner: how long it still waits, in ticks (30 hex is a beat)
OPCODE, REST, RETURN = 0x3FF, 0x0E, 0x08    # in an instruction: which one it is; to wait; the end
LONGEST = 20        # instructions looked at; between two waits of a virus are ten


def running(mem, *kinds):
    """Addresses of the runners of these kinds at work now, from the game's
    own list: a few reads, so it can be asked every poll."""
    out, runner = [], mem.u32(mem.u32(MANAGER) + RUNNING)
    for _ in range(MOST):
        if not runner:
            break
        if mem.u32(runner) in kinds:
            out.append(runner)
        runner = mem.u32(runner + BEFORE)
    return out


def wait(mem, runner):
    return struct.unpack("<f", mem.bytes(runner + WAIT, 4))[0]


def next_steps(mem, runner):
    """The numbers of the instructions this runner comes to when its wait is
    over, up to the next wait or the end. Both sides of an "if" are in it."""
    at, out = mem.u32(runner + NOW_START) + 4 * mem.u32(runner + NOW_AT), []
    while len(out) < LONGEST:
        word = mem.u32(at)
        if word & OPCODE in (REST, RETURN):
            break
        out.append(word & OPCODE)
        at += 4 + 4 * (word >> 10 & 15)     # past its arguments
    return out


def runners(mem):
    """Addresses of the runners of a story scene's script: a lesson, an ending."""
    return running(mem, *KINDS)


def places(mem, runner, script):
    """Addresses of the words saying where this runner is in a script: the
    position now (if it runs that script now) and in each place to go back
    to that is in that script."""
    out = []
    if mem.u32(runner + NOW_START) == script:
        out.append(runner + NOW_AT)
    for slot in range(BACK_SLOTS):
        if mem.u32(runner + BACK + 8 * slot) == script:
            out.append(runner + BACK + 8 * slot + 4)
    return out


def end_writes(mem, script, *ends):
    """(address, bytes) that send a script to the first of these instructions
    still ahead of it, in every runner running it or going back to it. Empty
    when it isn't running (or is at the last already)."""
    out = []
    for runner in runners(mem):
        for at in places(mem, runner, script):
            now = mem.u32(at)
            ahead = [word for word in ((end - script) // 4 for end in ends) if word > now]
            if ahead:
                out.append((at, min(ahead).to_bytes(4, "little")))
    return out


def lesson_end_writes(mem):
    """Send the drum lesson to its last instruction (a return): it then ends
    the game's own way."""
    return end_writes(mem, LESSON, LESSON_RETURN)


def ending_writes(mem):
    """Send an ending (ENDINGS) on: past the talk and the credits, to its fade
    or return; the last picture first to the narrator's goodbye. Its script shows those itself (no A), so
    nothing waits for them."""
    return [w for script, ends in ENDINGS.items() for w in end_writes(mem, script, *ends)]


def view(mem, ctx, args):
    """The dev server's "scripts" view: every script runner, with its position
    and the places to go back to, and every heap word that holds one of the
    scripts asked for (scripts=406020,...). Those are looked for in the whole
    heap (16 MB, tens of ms), so record that with --every 10."""
    lines = []
    for runner in runners(mem):
        now = (mem.u32(runner + NOW_START), mem.u32(runner + NOW_AT))
        back = [(mem.u32(runner + BACK + 8 * n), mem.u32(runner + BACK + 8 * n + 4))
                for n in range(BACK_SLOTS)]
        back = ["%X@%X" % b for b in back if b[0]]
        lines.append("runner %08X now %X@%X back %s" % (runner, now[0], now[1], " ".join(back)))
    scripts = [int(a, 16) for a in args.get("scripts", "").split(",") if a.strip()]
    if scripts:
        lines += ["word %08X holds %X" % (address, script)
                  for script, address in heap.holding(mem, scripts)]
    return "\n".join(lines)
