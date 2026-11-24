"""The game's current scene: the object that runs what is on screen. It says
which screen is open and where the cursor is. No speech here."""

import system

CURRENT, OBJECT = system.VERSION.CURRENT_SCENE, 4


def current(mem, kind):
    """The scene object, if the current scene is of this kind (its vtable),
    else None."""
    scene = mem.follow(CURRENT, OBJECT, 0)
    return scene if scene and mem.u32(scene) == kind else None
