"""The game's current scene: the object that runs what is on screen. It says
which screen is open and where the cursor is. No speech here."""

import system

CURRENT, OBJECT = system.VERSION.CURRENT_SCENE, 4
READY = system.VERSION.SCENE_READY


def current(mem, kind):
    """The scene object, if the current scene is of this kind (its vtable),
    else None."""
    scene = mem.follow(CURRENT, OBJECT, 0)
    return scene if scene and mem.u32(scene) == kind else None


def ready(mem):
    """Is the current scene in the player's hands: come in, no event playing?
    (True for scenes we don't know that about.)"""
    scene = mem.follow(CURRENT, OBJECT, 0)
    known = READY.get(mem.u32(scene)) if scene else None
    return known is None or mem.uint(scene + known[0], known[1]) == known[2]
