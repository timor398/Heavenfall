"""The game's touch buttons, and the screens' lists of them (docs/memory-map.md,
"Touch buttons"). No speech here.

A touch button keeps a state: 0 idle, 1 finger down on it, 2 finger slid off,
3 tapped. The screen acts when a tap has finished: the state was 3 and is not
any more (0024AB7C). So the mod taps by setting it to 3: on the next frame the
game's own code returns the button to idle, and the screen does what a finger
would have done, with its own sound and fade. The button's own sound belongs
to the finger, so that is played apart (tap_sound)."""

import system
from game import layers, panes, scene, sound, world_map
from game.language import game_text
from verticalblank.strings import joined

ENABLED, STATE, PANE = 0x24, 0x30, 0x0C
SOUNDS, LET_GO = 0x20, 4        # in a button a pointer to its two sounds; in those, the second
IDLE, TAPPED = 0, 3

LIST = system.VERSION.LIST_SCENE
LIST_PENDING = 0x20C            # the scene's next step, -1 while none is coming
LIST_LOWER = (0x234, 0x238)     # its two lower screens (earth and sky); +38 drawn
LIST_ICONS = ((0x64, "map_gameStageInfoD_T_to_shop"),       # the Café
              (0x68, "map_gameStageInfoD_T_to_treasure"))   # Challenge Land
DRAWN = 0x38
MAP_SCREEN, MAP_BUTTON = 0x230, 0x4C                         # the screen of the map's button, and the button in it


def can_tap(mem, button):
    """Switched on and idle (a button is switched off until it is unlocked)."""
    return bool(button and mem.u8(button + ENABLED) and mem.u8(button + STATE) == IDLE)


def tap_writes(button):
    return [(button + STATE, bytes([TAPPED]))]


def tap_sound(mem, button):
    """The number of the sound the button makes as a finger lets go of it
    (001BBFB0), None if it has none: then its screen plays one."""
    number = mem.u32(mem.u32(button + SOUNDS) + LET_GO)
    return None if number == sound.NONE else number


def game_list(mem):
    """[(name, button)] of the game list's touch icons that can be tapped now:
    only while the list is in the player's hands and nothing else is coming.
    An open map lies over the others."""
    here = scene.current(mem, LIST)
    if not here or not scene.ready(mem) or mem.u32(here + LIST_PENDING) != 0xFFFFFFFF:
        return []
    if world_map.is_open(mem, here):
        return map_button(mem, here, "map_btn_close")
    for lower in LIST_LOWER:
        screen = mem.pointer(here + lower)
        if screen and mem.u8(screen + DRAWN):
            return [(game_text(mem, "layout.msbt", label), mem.u32(screen + offset))
                    for offset, label in LIST_ICONS
                    if mem.u32(mem.u32(screen + offset)) == system.VERSION.TOUCH_ICON
                    and can_tap(mem, mem.u32(screen + offset))] + map_button(mem, here, "map_btn_open")
    return []


def map_button(mem, here, label):
    """[(name, button)] of the game list's button for the map, [] while it can't be tapped."""
    screen = mem.pointer(here + MAP_SCREEN)
    button = mem.pointer(screen + MAP_BUTTON) if screen and mem.u8(screen + DRAWN) else None
    return [(game_text(mem, "map.msbt", label), button)] if can_tap(mem, button) else []


# A screen built from its layout keeps its buttons in a list: +48 the first,
# each button's +04 the next. A button's +10 is its picture (with its words).
FIRST, NEXT, PICTURE, DISPLAY = 0x48, 0x04, 0x10, 0x30
COLUMN, ABOVE = 10, 50      # a label's distance from its button, in the layout's units
NEVER = ("btn_manual",)     # the 3DS manual crashes the game without the 3DS system files


def listed(mem, screen):
    """The buttons in a screen's list that can be tapped and are in view:
    the touch area within the screen and the picture showing. (A closed page
    is shrunk to nothing, or faded out with its touch areas left in place.)"""
    out, button = [], mem.pointer(screen + FIRST)
    while button and len(out) < 32 and mem.pointer(button) is not None:
        if mem.u32(button) != system.VERSION.TOUCH_ICON:
            break
        picture = mem.u32(button + PICTURE)
        if (can_tap(mem, button) and mem.pointer(button + PANE) is not None
                and layers.in_view(mem, mem.u32(button + PANE), mem.u8(screen + DISPLAY))
                and panes.is_pane(mem, picture)
                and layers.shows(mem, picture)
                and panes.name(mem, picture) not in NEVER):
            out.append(button)
        button = mem.pointer(button + NEXT)
    return out


def named(mem, screen, buttons):
    """[(name, button)]: the words on each button, as a sighted player reads
    them; where several buttons say the same ("Change"), the texts just above
    each in its column come first ("Control Guide, Buttons, Change")."""
    words = {b: joined(panes.words_in(mem, mem.u32(b + PICTURE), layers.shows)) for b in buttons}
    shared = {w for w in words.values() if list(words.values()).count(w) > 1}
    out = []
    for b in buttons:
        name = words[b]
        if name in shared or not name:
            x, y = layers.place(mem, mem.u32(b + PICTURE))
            above = [(ty, w) for p, ty, w in texts(mem, screen)
                     if abs(layers.place(mem, p)[0] - x) < COLUMN and 0 < ty - y < ABOVE]
            name = joined([w for _ty, w in sorted(above, reverse=True)] + [name])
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
    """(kind, touch buttons) of the Café's front page: a setting's page if one
    is open, else the settings with Close, else the Café's own icons (the
    voice; never the manual) with Settings. (None, []) if it has none. The
    game ignores the pages behind."""
    if not scene.current(mem, system.VERSION.CAFE_SCENE):
        return None, []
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
                return front, sorted(pairs, key=lambda pair: reading_order(mem, pair[1]))
    return None, []


def page(mem):
    """(which page of touch buttons is in front, [(name, button)] on it), or
    (None, []). A page is the same one each time the player comes back to it."""
    found = game_list(mem)
    if found:
        return LIST, found
    front, found = cafe(mem)
    if front == system.VERSION.CAFE_SETTING:    # one kind for the page of every setting
        front = (front, tuple(name for name, _button in found))
    return front, found


def buttons(mem):
    return page(mem)[1]
