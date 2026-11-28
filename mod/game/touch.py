"""The game's touch buttons, and the screens' lists of them (docs/memory-map.md,
"Touch buttons"). No speech here.

A touch button (made by 0017B6CC; the game list's icons are a variant, kind
TOUCH_ICON, made by 00255418) keeps a state: 0 idle, 1 finger down on it, 2
finger slid off, 3 tapped (let go on it). Each frame its screen passes it
the touch; the button copies its state to +31 first, then moves on. From 3
it goes back to 0 once its pressed look has played (at once if it has
none). The screen acts when a tap has finished: the state was 3 and is not
any more (0024AB7C).

A tap by the mod: the state set to 3. On its next frame the game's own code
returns the button to idle, and for that whole frame the screen sees "tap
finished" and does what a finger would have done, with its own sound and
fade. Nothing races the game's frames: the state stays put between them.
Confirmed by hand on the game list's Café icon, 2026-11-28."""

import system
from game import scene
from game.language import game_text

ENABLED, STATE, PANE = 0x24, 0x30, 0x0C
IDLE, TAPPED = 0, 3

LIST = system.VERSION.LIST_SCENE
LIST_PENDING = 0x20C            # the scene's next step, -1 while none is coming
LIST_LOWER = (0x234, 0x238)     # its two lower screens (earth and sky); +38 drawn
LIST_ICONS = ((0x64, "map_gameStageInfoD_T_to_shop"),       # the Café
              (0x68, "map_gameStageInfoD_T_to_treasure"))   # Challenge Land
DRAWN = 0x38


def can_tap(mem, button):
    """Switched on and idle (a button is switched off until it is unlocked)."""
    return bool(button and mem.u8(button + ENABLED) and mem.u8(button + STATE) == IDLE)


def tap_writes(button):
    return [(button + STATE, bytes([TAPPED]))]


def game_list(mem):
    """[(name, button)] of the game list's touch icons that can be tapped now:
    only while the list is in the player's hands and nothing else is coming."""
    here = scene.current(mem, LIST)
    if not here or not scene.ready(mem) or mem.u32(here + LIST_PENDING) != 0xFFFFFFFF:
        return []
    for lower in LIST_LOWER:
        screen = mem.pointer(here + lower)
        if screen and mem.u8(screen + DRAWN):
            return [(game_text(mem, "layout.msbt", label), mem.u32(screen + offset))
                    for offset, label in LIST_ICONS
                    if mem.u32(mem.u32(screen + offset)) == system.VERSION.TOUCH_ICON
                    and can_tap(mem, mem.u32(screen + offset))]
    return []


SCREENS = (game_list,)      # each: mem -> [(name, button)]; the first with buttons counts


def buttons(mem):
    for find in SCREENS:
        found = find(mem)
        if found:
            return found
    return []
