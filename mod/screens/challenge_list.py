"""The Challenge Train's list of challenges. The list is a wheel: five or six
name boxes (T_c_stage_00 on), all rewritten on every move, so the general
reader read them all. The chosen challenge is always in the middle box
(T_c_stage_02): its description (explainT) is the chosen one's, seen in
the log 2026-11-28 (Simplicity Is Best: "Let's start out simple", Bringing
Topknots Back: "your inner samurai"). Says the chosen one, "Super Hard!"
when it shows on it, its description, and the world, the charge and the help when they change. All
words are the game's."""

import system
from retroaccess.memory import Settled
from retroaccess.screen import Screen

from game import layers, panes, scene

KIND = system.VERSION.CHALLENGE_SCENE
CHOSEN, EXPLAIN = "T_c_stage_02", "explainT"
HARD = "T_Hard_08"      # "Super Hard!" of the middle box (under N_c_stage_02;
                        # hidden through its icon, icon_c_hard_02, when not hard)
AROUND = ("c_nameT", "money_T", "operationT")     # the world, the charge, the help


class ChallengeList(Screen):
    name = "challenge list"

    def __init__(self):
        self.layouts = layers.Layouts()
        self.settled = Settled()
        self.said = {}

    def boxes(self, mem):
        if scene.current(mem, KIND) is None:
            return None, {}
        screen, found = self.layouts.find(mem, (CHOSEN,))
        if screen is None or not self.layouts.visible(mem, screen, found[CHOSEN]):
            return None, {}
        return screen, found

    def words(self, mem, name):
        """The words of a box by name, on whichever screen has it (the
        description is on another screen than the list), if it shows."""
        screen, found = self.layouts.find(mem, (name,))
        if screen is None or not self.layouts.visible(mem, screen, found[name]):
            return ""
        return panes.text(mem, found[name])

    def detect(self, mem):
        return self.boxes(mem)[0] is not None

    def on_enter(self, ctx):
        self.settled.reset()
        self.said = {}

    def update(self, mem, ctx):
        screen, found = self.boxes(mem)
        if screen is None:
            return
        now = {name: self.words(mem, name) for name in (CHOSEN, HARD, EXPLAIN) + AROUND}
        if not now.get(CHOSEN):
            return
        now = self.settled.update(tuple(sorted(now.items())))
        if now is None:
            return
        now = dict(now)
        if now.get(CHOSEN) == self.said.get(CHOSEN) and now.get(EXPLAIN) == self.said.get(EXPLAIN):
            return
        parts = [now.get(CHOSEN), now.get(HARD), now.get(EXPLAIN)]
        parts += [now[n] for n in AROUND if now.get(n) and now.get(n) != self.said.get(n)]
        self.said = now
        ctx.announce([p for p in parts if p], "CHALLENGE: {}")
