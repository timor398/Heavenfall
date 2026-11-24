"""The file menu: "Select save data!", then the slot under the cursor: its
number, name and Flow. All words are the game's own."""

from retroaccess.memory import Settled
from retroaccess.screen import Screen

from game import panes

SLOTS = 4
TITLE, GROUP = "T_file_top", "N_file"
CURSOR, NAME, FLOW, SCORE = "P_cursor_%02d", "T_name_%02d", "T_nori_t_%02d", "T_nori_%02d"


class FileMenu(Screen):
    name = "file menu"

    def __init__(self):
        self.panes = panes.Panes([TITLE, GROUP] + [
            part % i for i in range(SLOTS) for part in (CURSOR, NAME, FLOW, SCORE)])
        self.settled = Settled()
        self.slot = None
        self.title = True       # still to say

    def detect(self, mem):
        return self.panes.ready(mem) and panes.visible(mem, self.panes[GROUP])

    def on_enter(self, ctx):
        self.settled.reset()
        self.slot, self.title = None, True

    def cursor(self, mem):
        """The slot under the cursor, None between two slots."""
        on = [i for i in range(SLOTS) if panes.visible(mem, self.panes[CURSOR % i])]
        return on[0] if len(on) == 1 else None

    def update(self, mem, ctx):
        slot = self.settled.update(self.cursor(mem))
        if slot is None or slot == self.slot:
            return
        self.slot = slot

        def words(part):
            return panes.text(mem, self.panes[part % slot])

        parts = [panes.text(mem, self.panes[TITLE])] if self.title else []
        self.title = False
        parts += [str(slot + 1), words(NAME), words(FLOW) + " " + words(SCORE)]
        ctx.announce([p for p in parts if p.strip()], "FILE MENU slot %d: {}" % slot)
