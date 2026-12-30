"""Start or Select skips a story talk, an ending with credits, the picture after
the last talk of the story, the game records after that (how often each game
was played), or the drum lesson. Says nothing: the game's own jingle and what comes next tell.

- A story talk: the talk box is set to "every line shown, A just let go", and
  the game ends the talk itself, with everything it does at the end. If a
  line ahead has commands that act on the game (a question, coins, a notice),
  the skip stops there: that line comes on A, and a press again ends the rest.
  Never the box of a cutscene: its script runs the lines, and the game
  crashes when the box ends under it.
- An ending with credits, the last picture and the game records: the script is
  sent on to its fade, and the song fades out with it and stops: the script
  leaves it playing, because it waits for the song's end itself. After the
  last picture the narrator says goodbye first; a press again ends that.
- The drum lesson: its script is sent to its last instruction, a return. Not
  when it is played again from the Café ("Play Intro"): then someone wants to
  hear it. The first time comes after the file menu, so the last of those two
  scenes seen tells which it is.

Read from the game's own buttons, so a controller works too. The game has
Start and Select as one button there. It gets the press as well: a story talk
doesn't use it, and a rhythm game still pauses."""

from verticalblank.screen import Screen

import system
from game import scene, sound, talk, tickflow

BUTTONS, MENU = system.VERSION.BUTTONS, 0x08     # Start or Select
SONG_FADE = 90      # frames; the picture is black a moment later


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
            for addr, data in sound.stop_writes(mem, SONG_FADE):
                ctx.write(addr, data, "stop the ending's song")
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
