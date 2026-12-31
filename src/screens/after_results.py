"""The results of a game go on by themselves, faster than the words. So
everything waits for them to be said, and so does the first text after them,
whichever screen says it: one flag for all."""

from game import scene


class AfterResults:
    def __init__(self):
        self.waiting = False    # the results show, or nothing was said since

    def watch(self, mem):
        self.waiting = self.waiting or scene.is_results(mem)


AFTER_RESULTS = AfterResults()
