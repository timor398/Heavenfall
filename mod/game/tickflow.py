"""The game's script runner (Tickflow, the language of its scripts: every
rhythm game and story scene is one; docs/resources.md). Where a script is,
and where it goes back to. No speech here. docs/memory-map.md, "Tickflow".

A runner object (kinds SCRIPT_RUNNERS, in the heap) holds the script it runs
now (+0C start, +14 position in 4-byte words) and the places to go back to,
one per call made (+68 on, 8 bytes each: start, position after the call).
Seen live in the drum lesson, 2026-11-28."""

import struct

import system

KINDS = system.VERSION.SCRIPT_RUNNERS
NOW_START, NOW_AT = 0x0C, 0x14
BACK, BACK_SLOTS = 0x68, 16
LESSON, LESSON_RETURN = system.VERSION.LESSON, system.VERSION.LESSON_RETURN
ENDINGS = system.VERSION.ENDINGS


def runners(mem):
    """Addresses of the script runners in the heap (every kind in KINDS).
    Reads the whole heap (about 16 MB, a few milliseconds): only on a key
    press."""
    start, size = system.SYSTEM.regions["heap"]
    heap = mem.bytes(start, size)
    found = []
    for kind in KINDS:
        want = struct.pack("<I", kind)
        at = heap.find(want)
        while at != -1:
            if at % 4 == 0:
                found.append(start + at)
            at = heap.find(want, at + 1)
    return found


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


def end_writes(mem, script, end):
    """(address, bytes) that send a script to the instruction at end, in
    every runner running it or going back to it. Empty when it isn't
    running (or is there already)."""
    word = (end - script) // 4
    return [(at, word.to_bytes(4, "little")) for runner in runners(mem)
            for at in places(mem, runner, script) if mem.u32(at) < word]


def lesson_end_writes(mem):
    """Send the drum lesson to its last instruction (a return): it then ends
    the game's own way."""
    return end_writes(mem, LESSON, LESSON_RETURN)


def ending_writes(mem):
    """Send an ending with credits (ENDINGS) on to its fade or return, past
    the talk and the credits. Its script shows those itself (no A), so
    nothing waits for them."""
    return [w for script, end in ENDINGS.items() for w in end_writes(mem, script, end)]


def view(mem, ctx, args):
    """The dev server's "scripts" view (was tools/scripts_running.py): every
    script runner (the script it runs now and its position, the places to go
    back to) and every heap word holding one of the scripts asked for
    (scripts=406020,...). Reads the whole heap when scripts are asked for
    (16 MB, tens of ms): record it every 10 polls (twice a second, as the
    script did): `dev record scripts --whole --every 10 --folder "<date>
    <what>" scripts=406020`."""
    lines = []
    for runner in runners(mem):
        now = (mem.u32(runner + NOW_START), mem.u32(runner + NOW_AT))
        back = [(mem.u32(runner + BACK + 8 * n), mem.u32(runner + BACK + 8 * n + 4))
                for n in range(BACK_SLOTS)]
        back = ["%X@%X" % b for b in back if b[0]]
        lines.append("runner %08X now %X@%X back %s" % (runner, now[0], now[1], " ".join(back)))
    scripts = [int(a, 16) for a in args.get("scripts", "").split(",") if a.strip()]
    if scripts:
        start, size = system.SYSTEM.regions["heap"]
        heap = mem.bytes(start, size)
        for script in scripts:
            want = struct.pack("<I", script)
            at = heap.find(want)
            while at != -1:
                if at % 4 == 0:
                    lines.append("word %08X holds %X" % (start + at, script))
                at = heap.find(want, at + 1)
    return "\n".join(lines)
