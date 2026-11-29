"""The game's own sounds, read from the game file (romfs sound/group, one
.bcgrp per game) so a cue can play one itself: from one side, at another
pitch. Read once each, when first asked; nothing is saved. No sound here.
docs/memory-map.md, "Sounds in the game file"."""

import functools
import os

import paths
from retroaccess.systems import n3ds_sound
from retroaccess.systems.n3ds_files import romfs_files

FOLDER = os.path.join("sound", "group")

@functools.lru_cache(maxsize=None)
def _group(name):
    for path, at, size in romfs_files(paths.game()):
        if os.path.basename(path) == name and os.path.basename(os.path.dirname(path)) == "group":
            with open(paths.game(), "rb") as game:
                game.seek(at)
                return n3ds_sound.cgrp(game.read(size))
    raise ValueError("no sound group " + name)

@functools.lru_cache(maxsize=None)
def notes(group, label):
    """[(samples, rate, key)] of every note the sound can play, in the
    script's order (a sound picking one of two pitches gives both).
    samples: one channel at `rate` per second, as the instrument's original
    key plays it; key minus the original key is how many semitones the
    game plays it higher (speed 2 ** (key / 12))."""
    files = _group(group)
    out = []
    for program, key in n3ds_sound.seq_notes(files["CSEQ"], label):
        wave, original = n3ds_sound.bank_region(files["CBNK"], program)
        rate, channels = n3ds_sound.cwav(n3ds_sound.war_wave(files["CWAR"], wave))
        out.append((channels[0], rate, key - original))
    return out
