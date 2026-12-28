"""The Challenge Train's list of challenges. The list is a wheel: five or six
name boxes (T_c_stage_00 on), all rewritten on every move, so the general
reader read them all. The chosen challenge is always in the middle box
(T_c_stage_02): its description (explainT) is the chosen one's, seen in
the log 2026-11-28 (Simplicity Is Best: "Let's start out simple", Bringing
Topknots Back: "your inner samurai"). Says the chosen one, "Super Hard!"
when it shows on it, its description, and the world, the charge and the
help when they change. All
words are the game's.

Once a challenge is chosen, its sign shows the same name, description and
charge: only what wasn't said already is said there. After the Yes/No
question (a box over the list) the list isn't said again."""

import system
from retroaccess.memory import Settled
from retroaccess.screen import Screen

from game import cursor, layers, panes, scene

KIND = system.VERSION.CHALLENGE_SCENE
CHOSEN, EXPLAIN = "T_c_stage_02", "explainT"
HARD = "T_Hard_08"      # "Super Hard!" of the middle box (under N_c_stage_02;
                        # hidden through its icon, icon_c_hard_02, when not hard)
AROUND = ("c_nameT", "money_T", "operationT")     # the world, the charge, the help
SIGN = "T_signboard"    # the sign once a challenge is chosen (seen in the log 2026-11-28)


class ChallengeList(Screen):
    name = "challenge list"

    def __init__(self):
        self.layouts = layers.Layouts()
        self.settled = Settled()
        self.said = {}
        self.keep = False       # back from a box over the list: what was said stands

    def boxes(self, mem):
        """(screen, panes) of the list, or of the sign that comes up once a
        challenge is chosen, if either shows."""
        if scene.current(mem, KIND) is None:
            return None, {}
        for name in (SIGN, CHOSEN):      # the sign first: the list may show under it
            screen, found = self.layouts.find(mem, (name,))
            if screen is not None and self.layouts.visible(mem, screen, found[name]):
                return screen, found
        return None, {}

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
        if not self.keep:
            self.said = {}
        self.keep = False

    def on_exit(self, ctx):
        # Back from a box laid over the list (the Yes/No question, pause):
        # the list is the same, so it isn't said again.
        self.keep = getattr(ctx.active, "overlay", False)

    def update(self, mem, ctx):
        screen, found = self.boxes(mem)
        if screen is None:
            return
        if SIGN in found:
            self.sign(mem, ctx, screen, found)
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
        place = cursor.challenge(mem)
        parts = [now.get(CHOSEN), now.get(HARD)]
        if place:
            parts += ctx.position(*place)
        parts.append(now.get(EXPLAIN))
        parts +=[now[n] for n in AROUND if now.get(n) and now.get(n) != self.said.get(n)]
        self.said = now
        ctx.announce([p for p in parts if p], "CHALLENGE: {}")

    def sign(self, mem, ctx, screen, found):
        """The sign once a challenge is chosen: the same name, description
        and charge as just said in the list. Only words not said yet."""
        shown = tuple(panes.text(mem, pane) for name, pane in sorted(found.items())
                      if mem.u32(pane) == panes.TEXT_BOX and self.layouts.visible(mem, screen, pane))
        shown = self.settled.update(shown)
        if shown is None:
            return
        said = set(self.said.values())
        new = [w for w in shown if w and w not in said]
        if new:
            ctx.announce(new, "CHALLENGE SIGN: {}")
        self.said.update({("sign", w): w for w in new})
