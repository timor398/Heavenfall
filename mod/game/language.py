"""Which language the game is running in. One text is read from the game file
in every language; the one that is in memory is the game's. No speech here."""

import system
from game import messages
from retroaccess.retroarch import RetroArchError

PART, LABEL = "game_info.msbt", "mascot_info_07"    # a text that differs in every language


def texts():
    """{language: that text's bytes}."""
    return messages.every_language(PART, LABEL)


class Language:
    AGAIN = 100     # polls before looking again when it wasn't found

    def __init__(self):
        self.texts = None
        self.found = None       # (language, address, bytes)
        self.last = None        # the language last found, for words asked for without the memory
        self.wait = 0

    def now(self, mem):
        """The language ("EN", ...), None if it can't be told yet."""
        try:
            if self.found and mem.bytes(self.found[1], len(self.found[2])) == self.found[2]:
                return self.found[0]
            self.found = None
            if self.wait:
                self.wait -= 1
                return None
            self.wait = self.AGAIN
            if self.texts is None:
                self.texts = texts()
            start, size = system.SYSTEM.regions["heap"]
            heap = mem.bytes(start, size)
        except RetroArchError:
            return None
        for language, data in self.texts.items():
            at = heap.find(data)
            if at >= 0:
                self.found, self.wait = (language, start + at, data), 0
                self.last = language
                return language
        return None


LANGUAGE = Language()


def game_text(mem, part, label):
    """A text of the game's by label, in the language being played (English
    until that is known), as plain words."""
    return plain(messages.raw(LANGUAGE.now(mem) or "EN", part, label))


def label_text(mem, label):
    """The same, whichever part of the game's texts holds the label."""
    return plain(messages.by_label(LANGUAGE.now(mem) or "EN", label))


def plain(words):
    """A text's UTF-16 bytes as the words said, the way a text box's are."""
    from game import panes
    words = words or b""
    units = [words[k] | words[k + 1] << 8 for k in range(0, len(words) - 1, 2)]
    end = panes.text_end(units + [0])
    return panes.speakable(units[:end])
