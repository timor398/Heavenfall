"""The game's current scene: the object that runs what is on screen. It says
which screen is open and where the cursor is. No speech here."""

import system

CURRENT, OBJECT = system.VERSION.CURRENT_SCENE, 4
READY = system.VERSION.SCENE_READY
NUMBER = 0x98       # in every scene object: its number (docs/resources.md, "Scene numbers")
RESULTS = 0x4A      # after a game: the comments, the score, the coins, the closing line


def current(mem, kind):
    """The scene object, if the current scene is of this kind (its vtable),
    else None."""
    scene = mem.follow(CURRENT, OBJECT, 0)
    return scene if scene and mem.u32(scene) == kind else None


def number(mem):
    """The current scene's number, or None."""
    scene = mem.follow(CURRENT, OBJECT, 0)
    return mem.u32(scene + NUMBER) if scene else None


def ready(mem):
    """Is the current scene in the player's hands: come in, no event playing?
    (True for scenes we don't know that about.)"""
    scene = mem.follow(CURRENT, OBJECT, 0)
    known = READY.get(mem.u32(scene)) if scene else None
    return known is None or mem.uint(scene + known[0], known[1]) == known[2]


def is_results(mem):
    """Do the results of a game show? The game goes through them by itself."""
    return number(mem) == RESULTS
