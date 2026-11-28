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
from game import layers, panes, scene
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


# A screen built from its layout keeps its buttons in a list: +48 the first,
# each button's +04 the next. A button's +10 is its picture (with its words).
FIRST, NEXT, PICTURE, DISPLAY = 0x48, 0x04, 0x10, 0x30
COLUMN, ABOVE = 10, 50      # a label's distance from its button, in the layout's units
NEVER = ("btn_manual",)     # the 3DS manual crashes the game without the 3DS system files


def listed(mem, screen):
    """The buttons in a screen's list that can be tapped and are in view:
    the touch area within the screen and the picture showing. (A page that
    was closed is either shrunk to nothing, or faded out with its touch
    areas left in place: the control type page after a choice, 2026-11-28.)"""
    out, button = [], mem.pointer(screen + FIRST)
    while button and len(out) < 32 and mem.pointer(button) is not None:
        if mem.u32(button) != system.VERSION.TOUCH_ICON:
            break
        picture = mem.u32(button + PICTURE)
        if (can_tap(mem, button) and mem.pointer(button + PANE) is not None
                and layers.in_view(mem, mem.u32(button + PANE), mem.u8(screen + DISPLAY))
                and panes.named(mem, picture, panes.name(mem, picture))
                and layers.shows(mem, picture)
                and panes.name(mem, picture) not in NEVER):
            out.append(button)
        button = mem.pointer(button + NEXT)
    return out


def named(mem, screen, buttons):
    """[(name, button)]: the words on each button, as a sighted player reads
    them; where several buttons say the same ("Change"), the texts just above
    each in its column come first ("Control Guide, Buttons, Change")."""
    words = {b: ", ".join(panes.words_in(mem, mem.u32(b + PICTURE), layers.shows)) for b in buttons}
    shared = {w for w in words.values() if list(words.values()).count(w) > 1}
    out = []
    for b in buttons:
        name = words[b]
        if name in shared or not name:
            x, y = layers.place(mem, mem.u32(b + PICTURE))
            above = [(ty, w) for p, ty, w in texts(mem, screen)
                     if abs(layers.place(mem, p)[0] - x) < COLUMN and 0 < ty - y < ABOVE]
            name = ", ".join([w for _ty, w in sorted(above, reverse=True)] + ([name] if name else []))
        if name:
            out.append((name, b))
    return out


def place(mem, button):
    """Where a button's touch area is on screen, rounded (two buttons at one
    place: a toggle, one shown at a time)."""
    pane = mem.pointer(button + PANE)
    if pane is None:        # the button itself if its area can't be read
        return button
    x, y = layers.place(mem, pane)
    return round(x), round(y)


def reading_order(mem, button):
    """Top to bottom, then left to right, as the buttons are read on screen."""
    x, y = layers.place(mem, mem.u32(button + PANE))
    return (-round(y / COLUMN), x)


def texts(mem, screen):
    """(pane, height, words) of the text boxes showing on a screen."""
    out = []
    for pane in panes.tree(mem, screen).values():
        if mem.u32(pane) == system.VERSION.TEXT_BOX and layers.shows(mem, pane):
            words = panes.text(mem, pane)
            if words:
                out.append((pane, layers.place(mem, pane)[1], words))
    return out


def cafe(mem):
    """The Café's touch buttons, front page first: a setting's page if one is
    open, else the settings with Close, else the Café's own icons (the voice;
    never the manual) with Settings. Pages behind are ignored by the game
    (tried: the voice icon while the settings were open, 2026-11-28)."""
    if not scene.current(mem, system.VERSION.CAFE_SCENE):
        return []
    pages = {}
    for screen in layers.screens(mem):
        found = listed(mem, screen)
        if found:
            pages.setdefault(mem.u32(screen), []).append((screen, found))
    v = system.VERSION
    for front, with_icon in ((v.CAFE_SETTING, False), (v.CAFE_SETTINGS, True), (v.CAFE_LOWER, True)):
        if front in pages:
            shown = pages[front] + (pages.get(v.CAFE_SETTINGS_ICON, []) if with_icon else [])
            pairs = [pair for screen, found in shown for pair in named(mem, screen, found)]
            if pairs:           # a page with no named button doesn't hide the ones behind
                return sorted(pairs, key=lambda pair: reading_order(mem, pair[1]))
    return []


SCREENS = (game_list, cafe)     # each: mem -> [(name, button)]; the first with buttons counts


def buttons(mem):
    for find in SCREENS:
        found = find(mem)
        if found:
            return found
    return []
