"""Which version of the game is running, for a player who has more than one.
The rest of the mod is made for one version from the start (mod/system.py), so
this is settled before anything else is loaded."""

import os
import time

import paths
import versions
from verticalblank.systems import EmulatorError
from verticalblank.systems.n3ds import N3ds, N3dsReader

# A piece of the code that is different in every version: the title's number is in it (00101190)
MARK, MARK_SIZE = 0x1180, 0x40


class Megamix(N3ds):
    def connect(self):
        return N3dsReader(self.layouts, (self.text + MARK, self.code[MARK:MARK + MARK_SIZE]))


def is_running(system):
    try:
        system.connect().read(*system.probe)
    except EmulatorError:       # no emulator, no game in it yet, or another version
        return False
    return True


def choose(say, log, every=1.0):
    """With more than one version on this computer, wait until one runs and
    take that one. say() is called once if none runs yet."""
    games = paths.games()
    if len(games) < 2:
        return
    systems = {product: Megamix(path, heap=versions.of(path).HEAP) for product, path in games.items()}
    told = False
    while True:
        for product, system in systems.items():
            if is_running(system):
                log("the game that is running: " + product)
                paths.only(product)
                return
        if not told:
            log("%s are all on this computer, waiting for one to run" % ", ".join(systems))
            say()
            told = True
        time.sleep(every)
