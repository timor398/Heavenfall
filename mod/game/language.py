"""Which language the game is running in. One text is read from the game file
in every language; the one that is in memory is the game's. No speech here."""

import system
from game import messages
from verticalblank.textfile import rows

PART, LABEL = "game_info.msbt", "mascot_info_07"    # a text that differs in every language


def texts():
    """{language: that text's bytes}."""
    return messages.every_language(PART, LABEL)


class Language:
    AGAIN = 300     # polls (5 s) before looking again when it wasn't found: that reads the whole heap

    def __init__(self):
        self.texts = None
        self.found = None       # (language, address, bytes)
        self.last = None        # the language last found, for words asked for without the memory
        self.wait = 0

    def now(self, mem):
        """The language ("EN", ...), None if it can't be told yet."""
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
        for language, data in self.texts.items():
            at = heap.find(data)
            if at >= 0:
                self.found, self.wait = (language, start + at, data), 0
                self.last = language
                return language
        return None


LANGUAGE = Language()


def game_text(mem, part, label, numbers=None):
    """A text of the game's by label, in the language being played (English
    until that is known), as plain words. numbers: see panes.speakable."""
    return plain(messages.raw(LANGUAGE.now(mem) or "EN", part, label), numbers)


def label_text(mem, label):
    """The same, whichever part of the game's texts holds the label."""
    return plain(messages.by_label(LANGUAGE.now(mem) or "EN", label))


def plain(words, numbers=None):
    """A text's UTF-16 bytes as the words said, the way a text box's are."""
    from game import panes      # here, because panes needs the words, which need this file
    words = words or b""
    units = [words[k] | words[k + 1] << 8 for k in range(0, len(words) - 1, 2)]
    end = panes.text_end(units + [0])
    return panes.speakable(units[:end], numbers)


class QuietLines:
    """The game's lines in data/quiet_lines.txt, in the language being played,
    by when they are quiet: "never" read, or the name of a setting."""

    def __init__(self, path):
        self.labels = {}        # when -> labels
        for label, when, *_note in rows(path, 3, needs=2):
            self.labels.setdefault(when.strip(), []).append(label.strip())
        self.language, self.words = None, {}

    def get(self, mem, when):
        """The words of the lines that are quiet then."""
        language = LANGUAGE.now(mem)
        if language != self.language or not self.words:
            self.language = language
            self.words = {kind: {label_text(mem, label) for label in labels} - {""}
                          for kind, labels in self.labels.items()}
        return self.words.get(when, set())
