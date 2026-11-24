"""Where things are: one place for the mod, the tools and the tests. The
game file is never copied into this folder."""

import os

MOD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(MOD)
KIT = os.path.join(os.path.dirname(ROOT), "RetroAccessKit")
DATA = os.path.join(ROOT, "data")
WORDS = os.path.join(DATA, "words.tsv")
LOG = os.path.join(MOD, "mod.log")
RECORDINGS = os.path.join(ROOT, "recordings")
EXTRACTED = os.path.join(ROOT, "extracted")
GAME = (r"D:\RetroArch-Win64\downloads\rhythm heaven"
        r"\Rhythm Paradise Megamix (Europe) (EnFrDeEsIt) Decrypted_modified.3ds")
