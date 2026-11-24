"""The general reader: says every text that appears or changes, on any screen
that has no file of its own. Comes last in SCREENS.

A text is said once it has stayed the same for SETTLE polls, so one that is
typed letter by letter, or a counting number, is said when it is complete.
Texts that appear together are said together."""

from retroaccess.retroarch import RetroArchError
from retroaccess.screen import Screen

from game import layers


class Everything(Screen):
    name = "general reader"
    SETTLE = 5      # polls a text must stay the same (a quarter second)

    def __init__(self):
        self.texts = layers.Texts()
        self.reset()

    def reset(self):
        self.seen = {}      # (screen, box) -> [words, polls it was the same]
        self.said = {}      # (screen, box) -> words said

    def detect(self, mem):
        return True

    def on_enter(self, ctx):
        self.reset()

    def update(self, mem, ctx):
        try:
            now = self.texts.read(mem)
        except RetroArchError:
            return          # a screen is being built or torn down
        moving = False
        for key, words in now.items():
            old = self.seen.get(key)
            if old and old[0] == words:
                old[1] += 1
            else:
                old = self.seen[key] = [words, 1]
            moving = moving or (old[1] < self.SETTLE and self.said.get(key) != words)
        for key in [k for k in self.seen if k not in now]:
            del self.seen[key]
            self.said.pop(key, None)    # said again when it comes back
        if moving:
            return          # wait for the others that appeared with it
        parts, names = [], []
        for key, words in now.items():
            if self.said.get(key) != words:
                self.said[key] = words
                names.append(key[1])
                if words not in parts:      # outlines and shadows repeat a text
                    parts.append(words)
        ctx.announce(parts, "TEXT %s: {}" % " ".join(names))
