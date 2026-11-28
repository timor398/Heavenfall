"""Select skips a story talk to its last line (the user's wish: the story is
filler on later playthroughs). Says nothing: the next line the game shows is
read as usual.

How: while a line is on screen, the talk box's count of lines shown is set
so the next line is the last one, or the first one ahead whose commands act
on the game (game/talk.py). One A then shows that line, and the game ends
the talk itself, with everything it does at the end (the lock after an All
Clear opens after the talk). The opening talk is never skipped.

Select is read from the game's own buttons, so a controller works too. The
game gets Select as well; the talk box doesn't use it."""

from retroaccess.screen import Screen

import system
from game import talk

BUTTONS, SELECT = system.VERSION.BUTTONS, 0x04


class TalkSkip(Screen):
    name = "talk skip"

    def __init__(self):
        self.held = True        # held when the mod starts: not a press

    def detect(self, mem):
        return False            # never a screen of its own; see watch()

    def watch(self, mem, ctx):
        buttons = mem.follow(BUTTONS, 4, 4)
        held = bool(buttons and mem.u32(buttons) & SELECT)
        pressed, self.held = held and not self.held, held
        if not pressed:
            return
        at = talk.box(mem)
        target = talk.skip_target(mem, at) if at else None
        if target is None:
            ctx.log("SELECT: nothing to skip")
            return
        ctx.write(at + talk.SHOWN, target.to_bytes(4, "little"),
                  "skip %s to line %d of %d" % (talk.label(mem, at), target, mem.u32(at + talk.LINES)))
