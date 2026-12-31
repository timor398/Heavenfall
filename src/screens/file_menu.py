"""The file menu ("Select save data!"): the slot under the cursor, and the
list of a slot (Start, Change Mii, Delete). Which of them is open and where
the cursor is comes from the game's title scene; all words are the game's.

It speaks whenever one of them opens or comes back, and when the cursor
moves. Between them it says the game's messages, such as how to delete a slot
and that it is deleted. A question with buttons is system_question.py's."""

import system
from verticalblank.memory import Settled
from verticalblank.screen import Screen

from game import layers, panes, scene
from screens.parts import part
from settings import FLOW as FLOW_PART

KIND = system.VERSION.TITLE_SCENE
STATE, SLOT, BUTTON, SCREEN = 0xA4, 0xAC, 0xB0, 0xB8    # in the scene object
SLOTS, LIST = 4, 6      # states; the others are the title and the moves between
COUNT = {SLOTS: 4, LIST: 3}
TITLE = "T_file_top"
MESSAGE = "T_system_cmn"        # in the box the game puts over any screen
NAME, FLOW, SCORE, CHOICE = "T_name_%02d", "T_nori_t_%02d", "T_nori_%02d", "T_button_%02d"


class FileMenu(Screen):
    name = "file menu"

    def __init__(self):
        self.reset()

    def reset(self):
        self.settled = Settled()
        self.last = None        # (state, cursor) spoken last
        self.layouts = layers.Layouts()
        self.message = Settled()
        self.message_said = ""  # "": no message shows
        self.title = True       # still to say

    def detect(self, mem):
        here = scene.current(mem, KIND)
        # 0: the title screen. The states between are ours too, silently.
        return here is not None and mem.u8(here + STATE) >= 1

    def on_enter(self, ctx):
        self.reset()

    def update(self, mem, ctx):
        here = scene.current(mem, KIND)
        if here is None:
            return
        state = mem.u8(here + STATE)
        if state == SLOTS:
            now = (state, mem.u32(here + SLOT))
        elif state == LIST:
            now = (state, mem.u32(here + BUTTON))
        else:
            self.last = None    # between the two: the next one is spoken anew
            self.settled.reset()
            self.say_message(mem, ctx, state)
            return
        self.message_said = ""
        now = self.settled.update(now)
        if now is None or now == self.last:
            return
        screen = mem.pointer(here + SCREEN)
        found = panes.tree(mem, screen) if screen else {}

        def words(name):
            if "%" in name:
                name %= now[1]
            return panes.text(mem, found[name]) if name in found else ""

        if state == SLOTS:
            parts = [words(TITLE)] if self.title else []
            # the slot's number is its place too: "2 of 4", or only "2"
            parts += (ctx.position(now[1] + 1, COUNT[SLOTS]) or [str(now[1] + 1)]) + [
                words(NAME), part(FLOW_PART, (words(FLOW) + " " + words(SCORE)).strip())]
            self.title = False
        else:
            parts = [words(CHOICE)] + ctx.position(now[1] + 1, COUNT[LIST])
        self.last = now
        ctx.announce([p for p in parts if p], "FILE MENU state %d, cursor %d: {}" % now)

    def say_message(self, mem, ctx, state):
        """The message over the menu, once when it opens and when its words change."""
        screen, found = self.layouts.find(mem, (MESSAGE,))
        shows = screen and self.layouts.visible(mem, screen, found[MESSAGE])
        words = self.message.update(panes.text(mem, found[MESSAGE]) if shows else "")
        if words is None or words == self.message_said:
            return
        self.message_said = words
        if words:
            ctx.announce([words], "FILE MENU state %d, message: {}" % state)
