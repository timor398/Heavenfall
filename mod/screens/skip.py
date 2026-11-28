"""Start or Select skips a story talk, or the drum lesson (the user's wish:
the story is filler on later playthroughs). Says nothing: the game's own
jingle and what comes next tell.

How: while a line is on screen, the talk box is set to "every line shown, A
just let go" and the game ends the talk itself, with everything it does at
the end (the lock after an All Clear opens after the talk). If a line ahead
has commands that act on the game (a question, coins, a notice:
game/talk.py), the skip stops there instead: the count of lines shown is
set so that line comes on A, through the game's own way; a press again ends
the rest. Every talk, the opening too, but not a cutscene's (their script
runs the lines itself; ending the box under it crashed the game).

The endings with credits (Lush Tower's, the last one): their script is sent
on past the talk and the credits to its fade (game/tickflow.py, ENDINGS),
as with the drum lesson, and its song (which the script never stops) is
faded out through its volume slide (game/sound.py). The user's wish,
2026-11-28.

The drum lesson (the first time, and "Play Intro"): when no talk line shows,
the lesson's script is sent to its last instruction, a return (game/
tickflow.py). On the next A (or right away during the drumming) it ends the
game's own way and the game goes on: the narration the first time.
Confirmed by hand in "Play Intro", 2026-11-28.
Not in a replay (the user, 2026-11-28: someone replaying it wants to hear
it): Play Intro is only in the Café's settings, and the first time comes
after the file menu, so the last of those two scenes seen says which it is.
In a replay, Start and Select only pause, as in the game.

Read from the game's own buttons, so a controller works too. The game makes
Start and Select one button there (both 8, recordings/2026-11-28 select
button), so either skips; the user chose that. The game gets it as well: a
story talk doesn't use it, and outside talks nothing is skipped (a rhythm
game still pauses)."""

from retroaccess.screen import Screen

import system
from game import scene, sound, talk, tickflow

FADE = 30       # frames (half a second) for the ending's song to fade out
BUTTONS, MENU = system.VERSION.BUTTONS, 0x08     # Start or Select, seen live; A 1, B 2


class Skip(Screen):
    name = "skip"

    def __init__(self):
        self.held = True        # held when the mod starts: not a press
        self.from_cafe = False  # the Café came after the file menu: a replay

    def detect(self, mem):
        return False            # never a screen of its own; see watch()

    def watch(self, mem, ctx):
        if scene.current(mem, system.VERSION.CAFE_SCENE):
            self.from_cafe = True
        elif scene.current(mem, system.VERSION.TITLE_SCENE):
            self.from_cafe = False
        buttons = mem.follow(BUTTONS, 4, 4)
        held = bool(buttons and mem.u32(buttons) & MENU)
        pressed, self.held = held and not self.held, held
        if not pressed:
            return
        ending = tickflow.ending_writes(mem)
        if ending:
            for addr, data in ending:
                ctx.write(addr, data, "skip the ending")
            faded = False
            for song in system.VERSION.ENDING_SONGS:
                for addr, data in sound.fade_out_writes(mem, song, FADE):
                    ctx.write(addr, data, "fade out the ending's song %X" % song)
                    faded = True
            if not faded:
                ctx.log("START/SELECT: the ending's song was not found")
            return
        at = talk.box(mem)
        if at is None:
            self.lesson(mem, ctx)
            return
        if talk.in_cutscene(mem, at):
            ctx.log("START/SELECT: %s is a cutscene, not skipped" % talk.label(mem, at))
            return
        target = talk.skip_target(mem, at)
        if target is None:
            ctx.log("START/SELECT: nothing to skip")
            return
        lines = mem.u32(at + talk.LINES)
        why = "skip %s: %s" % (talk.label(mem, at), "end" if target == talk.END
                               else "to line %d of %d" % (target, lines))
        for addr, data in talk.skip_writes(at, target, lines):
            ctx.write(addr, data, why)

    def lesson(self, mem, ctx):
        writes = tickflow.lesson_end_writes(mem)
        if not writes:
            ctx.log("START/SELECT: nothing to skip")
        elif self.from_cafe:
            ctx.log("START/SELECT: the drum lesson replayed from the Café, not skipped")
            return
        for addr, data in writes:
            ctx.write(addr, data, "skip the drum lesson")
