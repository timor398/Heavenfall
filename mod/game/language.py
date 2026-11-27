"""Which language the game is running in. One text is read from the game file
in every language; the one that is in memory is the game's. No speech here."""

import os
import zlib

import paths
import system
from retroaccess.retroarch import RetroArchError
from retroaccess.systems.n3ds_files import msbt, romfs_files, sarc

FOLDERS = system.VERSION.LANGUAGE_FOLDERS
PART, LABEL = "game_info.msbt", "mascot_info_07"    # a text that differs in every language


def texts():
    """{language: that text's bytes}."""
    out = {}
    with open(paths.game(), "rb") as game:
        for name, at, size in romfs_files(paths.game()):
            language = FOLDERS.get(os.path.basename(os.path.dirname(name)))
            if language is None:
                continue
            game.seek(at)
            for part, data in sarc(zlib.decompress(game.read(size)[4:])):
                if os.path.basename(part) == PART:
                    out[language] = dict(msbt(data))[LABEL]
    return out


class Language:
    AGAIN = 100     # polls before looking again when it wasn't found

    def __init__(self):
        self.texts = None
        self.found = None       # (language, address, bytes)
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
                return language
        return None


LANGUAGE = Language()
