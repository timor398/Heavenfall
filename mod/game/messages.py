"""The game's own texts by label, in every language, from the game file
(docs/memory-map.md: the game file). Read once, when first needed. No
speech here."""

import os
import zlib

import paths
import system
from verticalblank.systems.n3ds_files import msbt, romfs_files, sarc

FOLDERS = system.VERSION.LANGUAGE_FOLDERS
_texts = None   # {(language, part, label): UTF-16 bytes}


def all_texts():
    global _texts
    if _texts is None:
        found = {}
        with open(paths.game(), "rb") as game:
            for name, at, size in romfs_files(paths.game()):
                language = FOLDERS.get(os.path.basename(os.path.dirname(name)))
                if language is None:
                    continue
                game.seek(at)
                for part, data in sarc(zlib.decompress(game.read(size)[4:])):
                    for label, words in msbt(data):
                        found[(language, os.path.basename(part), label)] = words
        _texts = found
    return _texts


def raw(language, part, label):
    """The text's UTF-16 bytes in that language, None if there is none."""
    return all_texts().get((language, part, label))


_by_label = None


def by_label(language, label):
    """The text's UTF-16 bytes, whichever part holds it (for labels that are
    in one part only, such as talk lines), None if there is none."""
    global _by_label
    if _by_label is None:
        _by_label = {(lang, name): words for (lang, p, name), words in all_texts().items()}
    return _by_label.get((language, label))


def every_language(part, label):
    """{language: UTF-16 bytes} of one text."""
    return {lang: words for (lang, p, name), words in all_texts().items()
            if p == part and name == label}
