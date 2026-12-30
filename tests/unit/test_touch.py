"""The touch keys (keys.py, game/touch.py) on a made-up game list, with the
real names from the game file (skipped without it): which icons can be
tapped, N steps and says, M taps."""

import os
import sys
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    import system
    from game import animations, scene, sound, touch, world_map
    from game.language import LANGUAGE
    from keys import TouchKeys
    from verticalblank.memory import Memory

HOLDER, SCENE, LOWER, CAFE, CHALLENGE = 0x08100000, 0x08200000, 0x08300000, 0x08400000, 0x08500000
SOUNDS, PLAYER = 0x08600000, 0x08700000
MAP, MAP_BUTTONS, MAP_BUTTON = 0x08800000, 0x08900000, 0x08A00000
CONFIRM = 0x10002C6     # SE_KETTEI_SMALL


class Ctx:
    def __init__(self):
        self.said, self.writes = [], []

    def log(self, words):
        pass

    def say(self, words, interrupt=True):
        self.said.append(words)

    def write(self, addr, data, why):
        self.writes.append((addr, bytes(data)))

    def position(self, at, count):
        return ["%d of %d" % (at, count)]


def u32(n):
    return n.to_bytes(4, "little")


def memory(cafe_on=1, challenge_on=1, cafe_state=0, pending=0xFFFFFFFF, coming_in=0, kind=None,
           let_go=0xFFFFFFFF, waiting=0, map_open=None):
    """map_open: None without the map and its button. let_go: the sound of both buttons. waiting: how many places in the list of sounds are taken."""
    data = bytearray(0x3000)
    at = system.VERSION.SOUND_PLAYER - 0x54D000
    data[at:at + 4] = u32(PLAYER)
    player = bytearray(sound.WAITING + sound.SIZE * sound.PLACES)
    for place in range(waiting):
        player[sound.WAITING + sound.SIZE * place] = 1
    at = scene.CURRENT - 0x54D000
    data[at:at + 4] = u32(HOLDER)
    holder = bytearray(16)
    holder[scene.OBJECT:scene.OBJECT + 4] = u32(SCENE)
    here = bytearray(0x300)
    here[0:4] = u32(kind or touch.LIST)
    here[0x200:0x204] = u32(coming_in)
    here[touch.LIST_PENDING:touch.LIST_PENDING + 4] = u32(pending)
    here[touch.LIST_LOWER[0]:touch.LIST_LOWER[0] + 4] = u32(LOWER)
    lower = bytearray(0x80)
    lower[touch.DRAWN] = 1
    lower[0x64:0x68], lower[0x68:0x6C] = u32(CAFE), u32(CHALLENGE)

    def button(on, state=0):
        b = bytearray(0x40)
        b[0:4] = u32(system.VERSION.TOUCH_ICON)
        b[touch.ENABLED], b[touch.STATE] = on, state
        b[touch.SOUNDS:touch.SOUNDS + 4] = u32(SOUNDS)
        return bytes(b)
    the_map = bytearray(0x100)
    if map_open is not None:
        here[touch.MAP_SCREEN:touch.MAP_SCREEN + 4] = u32(MAP_BUTTONS)
        here[world_map.MAP:world_map.MAP + 4] = u32(MAP)
        the_map[animations.LIST:animations.LIST + 4] = u32(MAP + 0x80)
        the_map[animations.COUNT] = 5
        the_map[0x80 + 4 * world_map.OPEN:0x84 + 4 * world_map.OPEN] = u32(MAP + 0xA0)
        the_map[0xA0 + animations.ON] = map_open
    buttons = bytearray(0x80)
    buttons[touch.DRAWN] = 1
    buttons[touch.MAP_BUTTON:touch.MAP_BUTTON + 4] = u32(MAP_BUTTON)
    return Memory([(MAP, bytes(the_map)), (MAP_BUTTONS, bytes(buttons)), (MAP_BUTTON, button(1)),
                   (0x54D000, bytes(data)), (HOLDER, bytes(holder)), (SCENE, bytes(here)),
                   (LOWER, bytes(lower)), (CAFE, button(cafe_on, cafe_state)),
                   (CHALLENGE, button(challenge_on)), (PLAYER, bytes(player)),
                   (SOUNDS, u32(0x10002B8) + u32(let_go))])


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class TouchTest(unittest.TestCase):

    def setUp(self):
        self.now = LANGUAGE.now
        LANGUAGE.now = lambda mem: "EN"

    def tearDown(self):
        LANGUAGE.now = self.now

    def test_the_icons(self):
        self.assertEqual([n for n, _b in touch.buttons(memory())], ["Café", "Challenges"])
        self.assertEqual([n for n, _b in touch.buttons(memory(challenge_on=0))], ["Café"])
        self.assertEqual([n for n, _b in touch.buttons(memory(map_open=0))], ["Café", "Challenges", "Open Map"])
        self.assertEqual([n for n, _b in touch.buttons(memory(map_open=1))], ["Close Map"])     # it covers the others

    def test_none_when_the_list_is_busy(self):
        self.assertEqual(touch.buttons(memory(pending=0x1D)), [])     # going somewhere already
        self.assertEqual(touch.buttons(memory(coming_in=0x101)), [])  # a talk playing
        self.assertEqual(touch.buttons(memory(cafe_state=1, challenge_on=0)), [])  # finger down
        self.assertEqual(touch.buttons(memory(kind=system.VERSION.CAFE_SCENE)), [])    # another scene

    def test_step_and_tap(self):
        keys, ctx, mem = TouchKeys(), Ctx(), memory()
        keys.tap(mem, ctx)                  # nothing chosen yet: does nothing
        self.assertEqual((ctx.said, ctx.writes), ([], []))
        keys.step(mem, ctx)
        keys.step(mem, ctx)
        keys.step(mem, ctx)                 # wraps around
        self.assertEqual(ctx.said, ["Café, 1 of 2", "Challenges, 2 of 2", "Café, 1 of 2"])
        keys.tap(mem, ctx)
        self.assertEqual(ctx.writes, [(CAFE + touch.STATE, bytes([touch.TAPPED]))])
        keys.step(mem, ctx)
        keys.tap(mem, ctx)
        self.assertEqual(ctx.writes[-1], (CHALLENGE + touch.STATE, bytes([touch.TAPPED])))

    def test_a_tap_plays_the_buttons_own_sound(self):
        tapped = (CAFE + touch.STATE, bytes([touch.TAPPED]))
        for waiting in (0, 2, sound.PLACES):
            keys, ctx, mem = TouchKeys(), Ctx(), memory(let_go=CONFIRM, waiting=waiting)
            keys.step(mem, ctx)
            keys.tap(mem, ctx)
            place = PLAYER + sound.WAITING + sound.SIZE * waiting       # the first free one
            played = [(place + sound.NUMBER, u32(CONFIRM)), (place + sound.IN_USE, b"\x01")]
            self.assertEqual(ctx.writes, (played if waiting < sound.PLACES else []) + [tapped])

    def pages(self, *pages):
        """What M says and taps on each (page, [(name, button)]) in turn, after N on the first."""
        keys, ctx, found = TouchKeys(), Ctx(), []
        old = touch.page
        self.addCleanup(setattr, touch, "page", old)
        touch.page = lambda mem: found[0]
        mem = memory()
        found[:] = [pages[0]]
        keys.step(mem, ctx)
        out = []
        for shown in pages:
            found[:] = [shown]
            ctx.said, ctx.writes = [], []
            keys.tap(mem, ctx)
            out.append(ctx.said or [addr - touch.STATE for addr, _data in ctx.writes])
        return out

    def test_each_page_keeps_its_button(self):
        game_list = ("list", [("Café", CAFE), ("Challenges", CHALLENGE)])
        cafe = ("café", [("Settings", CHALLENGE)])
        nothing = (None, [])                    # the shop: M there changes nothing
        self.assertEqual(self.pages(game_list, nothing, cafe, cafe, game_list),
                         [[CAFE], [], [], [], [CAFE]])       # nothing chosen in the Café: M does nothing there

    def test_a_toggle_is_tapped_again_at_its_place(self):
        self.assertEqual(self.pages(("café", [("English", CAFE)]), ("café", [("Japanese", CAFE)])), [[CAFE], [CAFE]])


if __name__ == "__main__":
    unittest.main()
