"""The game's current scene: the object that runs what is on screen. It says
which screen is open and where the cursor is. No speech here."""

import system
from game import layers, panes

CURRENT, OBJECT = system.VERSION.CURRENT_SCENE, 4
READY = system.VERSION.SCENE_READY
NUMBER = 0x98       # in every scene object: its number (docs/resources.md, "Scene numbers")
MENUS = {0x47, 0x48,            # the game list, a tower
         0x51, 0x52, 0x53,      # the Café, the shop, the museum
         0x54, 0x55, 0x56,      # badges, memories, mascots
         0x59, 0x5A}            # Challenge Land, the Challenge Train between two games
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


def is_menu(mem):
    """Is the current scene one where a move swaps the texts at once? Only
    someone talking is typed there (game/talk.py)."""
    return number(mem) in MENUS


def is_results(mem):
    """Do the results of a game show? The game goes through them by itself."""
    return number(mem) == RESULTS


def names_slide(mem):
    """Is the current scene one where a place's name slides in after a move,
    while its other texts still show the place before?"""
    scene = mem.follow(CURRENT, OBJECT, 0)
    return bool(scene) and mem.u32(scene) in system.VERSION.SLIDING_SCENES


TALK_BOX = system.VERSION.TALK_BOX
MOST = 0x1000           # bytes of a scene object
SCREEN_BYTES, CLOSE_BYTES = 0x80, 0x400
PANE_FROM, PANE_TO = 0x1C, 0x48     # in a pane: place, turn, scale, size, flags, opacity


def view(mem, ctx, args):
    """The dev server's "scene" view, to record while someone makes known
    presses: the scene object, the talk box, every screen drawn and its texts.
    close=4F3BC8,...: the kinds of screens to look at closely (more of their
    object, and each of their panes)."""
    close = {int(kind, 16) for kind in args.get("close", "").split(",") if kind.strip()}
    lines = []
    here = mem.follow(CURRENT, OBJECT, 0)
    if here:
        kind = mem.u32(here)
        size = min(mem.u32(here - 12), MOST) & ~3     # from the heap's block header
        lines.append("scene kind: %X at %X, %X bytes" % (kind, here, size))
        data = mem.bytes(here, size)
        for o in range(4, size, 4):
            lines.append("scene %X +%X: %s" % (kind, o, data[o:o + 4][::-1].hex()))
    talk = mem.u32(TALK_BOX) or None
    if talk:
        lines.append("talk at: %X" % talk)
        lines.append("talk label: %s" % mem.bytes(talk + 0x18, 0x21).split(b"\0")[0].decode("ascii", "replace"))
        for name, o, size in (("step", 4, 1), ("step before", 5, 1), ("lines", 0x44, 4),
                              ("shown", 0x48, 4), ("letters", 0x58, 2), ("paused", 0x5A, 1),
                              ("choice taken", 0x108, 4)):
            lines.append("talk %s: %d" % (name, mem.uint(talk + o, size)))
    for screen in layers.screens(mem):
        kind = mem.u32(screen)
        data = mem.bytes(screen, CLOSE_BYTES if kind in close else SCREEN_BYTES)
        name = "screen %X" % kind
        lines.append("%s: drawn" % name)
        for o in range(0x10, len(data), 4):
            lines.append("%s +%X: %s" % (name, o, data[o:o + 4][::-1].hex()))
        if kind in close:
            for box, pane in panes.tree(mem, screen).items():
                lines.append("pane %X %s: %s" % (kind, box, mem.bytes(pane + PANE_FROM, PANE_TO - PANE_FROM).hex()))
    for (screen, box), words in layers.Texts().read(mem).items():
        lines.append("text %s: %s" % (box, words))
    return "\n".join(lines)
