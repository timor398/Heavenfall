"""Start or Select ends a story talk (the user's wish: the story is filler on later
playthroughs). Says nothing: the game's own jingle and what comes next tell.

How: while a line is on screen, the talk box is set to "every line shown, A
just let go" and the game ends the talk itself, with everything it does at
the end (the lock after an All Clear opens after the talk). If a line ahead
has commands that act on the game (a question, coins, a notice, music:
game/talk.py), the skip stops there instead: the count of lines shown is
set so that line comes on A, through the game's own way; a press again ends
the rest. The opening talk is never skipped.

Read from the game's own buttons, so a controller works too. The game makes
Start and Select one button there (both 8, recordings/2026-11-28 select
button), so either skips; the user chose that. The game gets it as well: a
story talk doesn't use it, and outside talks nothing is skipped (a rhythm
game still pauses)."""

from retroaccess.screen import Screen

import system
from game import talk

BUTTONS, MENU = system.VERSION.BUTTONS, 0x08     # Start or Select, seen live; A 1, B 2


class TalkSkip(Screen):
    name = "talk skip"

    def __init__(self):
        self.held = True        # held when the mod starts: not a press

    def detect(self, mem):
        return False            # never a screen of its own; see watch()

    def watch(self, mem, ctx):
        buttons = mem.follow(BUTTONS, 4, 4)
        held = bool(buttons and mem.u32(buttons) & MENU)
        pressed, self.held = held and not self.held, held
        if not pressed:
            return
        at = talk.box(mem)
        target = talk.skip_target(mem, at) if at else None
        if target is None:
            ctx.log("START/SELECT: nothing to skip")
            return
        lines = mem.u32(at + talk.LINES)
        why = "skip %s: %s" % (talk.label(mem, at), "end" if target == talk.END
                               else "to line %d of %d" % (target, lines))
        for addr, data in talk.skip_writes(at, target, lines):
            ctx.write(addr, data, why)
