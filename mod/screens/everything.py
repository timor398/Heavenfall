"""The general reader: says every text that appears or changes, on any screen
that has no file of its own. Comes last in SCREENS.

- A text is said once it has stayed the same for SETTLE polls. If it then
  grows (dialogue is typed, with pauses), only the new part is said, after
  the part before.
- Texts that appear together are said together, top screen first, from top
  to bottom (so a speaker's name comes before the line).
- Texts that only came in addition wait for the ones before; when something
  said earlier changed or went away, they cut it off.
- While someone talks, the rest of the screen waits."""

from retroaccess.retroarch import RetroArchError
from retroaccess.screen import Screen

from game import layers
from words import local

DIALOGUE = "T_window"       # the box of a talking character
# Comes in late, and belongs before the box it is listed for: that one waits for
# it (the game list: the name fades in after the description).
WAIT_FOR = {"explainT_game": "titleT_game1"}
# Said only when it changes, not when it appears: box -> our words for it.
ON_CHANGE = {"moneyT": "coins"}


class Everything(Screen):
    name = "general reader"
    LATE = 30       # polls to wait for it at most (a second and a half)
    SETTLE = 5      # polls a text must stay the same (a quarter second)

    def __init__(self):
        self.texts = layers.Texts()
        self.counts = {}    # ON_CHANGE box name -> its last words, kept over screens
        self.reset()

    def reset(self):
        self.seen = {}      # (screen, box) -> [words, polls it was the same]
        self.said = {}      # (screen, box) -> words said
        self.gone = True    # something said is no longer there: cut it off

    def detect(self, mem):
        return True

    def on_enter(self, ctx):
        self.reset()

    def update(self, mem, ctx):
        try:
            now = self.texts.read(mem)
        except RetroArchError:
            return          # a screen is being built or torn down
        for key in [k for k in self.seen if k not in now]:
            del self.seen[key]
            if self.said.pop(key, None):        # said again when it comes back
                self.gone = True
        talking = {key[0] for key in now if key[1] == DIALOGUE}
        if talking:
            now = {k: w for k, w in now.items() if k[0] in talking}
        moving = False
        for key, words in now.items():
            old = self.seen.get(key)
            if old and old[0] == words:
                old[1] += 1
            else:
                old = self.seen[key] = [words, 1]
            moving = moving or (old[1] < self.SETTLE and self.said.get(key) != words)
        shown = {name for _, name in now}
        for (screen, name), words in now.items():
            first = WAIT_FOR.get(name)
            if (first and first not in shown and self.said.get((screen, name)) != words
                    and self.seen[(screen, name)][1] < self.LATE):
                moving = True
        if moving:
            return          # wait for the others that appeared with it
        parts, names = [], []
        for key, words in now.items():
            before = self.said.get(key)
            if before == words:
                continue
            self.said[key] = words
            if key[1] in ON_CHANGE:
                last, self.counts[key[1]] = self.counts.get(key[1]), words
                if last is not None and last != words:
                    names.append(key[1])
                    parts.append(local(mem, ON_CHANGE[key[1]]).format(words))
                continue
            names.append(key[1])
            if before and words.startswith(before):
                words = words[len(before):].strip()
            elif before:
                self.gone = True
            if words and words not in parts:    # outlines and shadows repeat a text
                parts.append(words)
        if parts:
            said = ", ".join(parts)
            ctx.log("TEXT %s: %s" % (" ".join(names), said))
            ctx.say(said, interrupt=self.gone)
            self.gone = False
