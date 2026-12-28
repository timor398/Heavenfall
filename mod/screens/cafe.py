"""The Café. The general reader, with its counters put in words: "Shop, you
have 3 Flow Balls, 522 coins". On the screen a picture says what they are."""

from game import cafe, scene
from screens.everything import Everything
from words import amount, local


class Cafe(Everything):
    name = "Café"

    def detect(self, mem):
        return scene.current(mem, cafe.KIND) is not None

    def dress(self, mem, now, ctx):
        out, first = {}, True
        for key, words in now.items():
            if key[1] in cafe.COUNTERS:
                words = amount(mem, cafe.COUNTERS[key[1]], words)
                if first:
                    words, first = local(mem, "you_have").format(words), False
            out[key] = words
        return out
