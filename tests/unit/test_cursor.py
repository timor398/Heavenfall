"""Where the player is in each menu (game/cursor.py), on a small made-up
memory laid out as the game's code says, and on a real copy of the game list."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    import system
    from game import cursor, medals, museum, shop
    from verticalblank import systems
    from verticalblank.memory import LiveMemory
    from test_other_text import STATES, copy
    V = system.VERSION

DATA, HEAP = 0x540000, 0x8000000
HOLDER, SCENE, A, B, C, SAVE = (HEAP + 0x1000 * n for n in range(6))


def memory(kind, words=(), bytes_=()):
    """The current scene is of this kind; (address, value) pairs on top."""
    data, heap = bytearray(0x10000), bytearray(0x10000)

    def put(addr, value, size):
        area, start = (heap, HEAP) if addr >= HEAP else (data, DATA)
        area[addr - start:addr - start + size] = value.to_bytes(size, "little")
    for addr, value in ((V.CURRENT_SCENE, HOLDER), (HOLDER + 4, SCENE), (SCENE, kind), *words):
        put(addr, value, 4)
    for addr, value in bytes_:
        put(addr, value, 1)
    pieces = [(DATA, bytes(data)), (HEAP, bytes(heap))]
    return LiveMemory(systems.RomFile(pieces + system.SYSTEM.rom().pieces).read)


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class CursorTests(unittest.TestCase):
    def at(self, kind, words=(), bytes_=()):
        return cursor.position(memory(kind, words, bytes_))

    def test_a_menu_we_do_not_know(self):
        self.assertIsNone(self.at(V.SICK_BEATS_SCENE))

    def test_the_game_list(self):
        def row(kind, at, count=4, order=()):
            return self.at(V.LIST_SCENE, [
                (SCENE + 0x1E8, A), (A + 0x204, A + 0x400), (A + 0x218, 2), (A + 0x21C, 1),
                (A + 0x404, B), (B + 0x124, count), (B + 0x128, at), (B + 0x11C, C),
                *((C + 4 * n, place) for n, place in enumerate(order))], [(B + 0xC, kind)])
        self.assertEqual(row(0, 2), (3, 4))
        self.assertEqual(row(2, 0, 3), (1, 3))
        self.assertEqual(row(1, 0, 3, (2, 0, 1)), (2, 3))      # in the row's own order
        self.assertIsNone(row(1, 5, 3, (2, 0, 1)))
        self.assertIsNone(row(0, 4))        # past the end: nothing rather than "5 of 4"

    @unittest.skipUnless(HAVE_GAME and os.path.isdir(STATES), "needs the recordings")
    def test_the_real_game_list(self):
        self.assertEqual(cursor.position(copy("game select karate man.pickle")), (2, 4))

    def test_a_tower(self):
        self.assertEqual(self.at(V.TOWER_SCENE, [(SCENE + 0xF8, 4)]), (5, 5))

    def test_the_cafe(self):
        def cafe(place, half, last=0):
            return self.at(V.CAFE_SCENE, [(SCENE + 0xD8, half), (V.SAVE, SAVE), (SAVE + medals.FILE, 1)],
                           [(SCENE + 0xD4, place), (SAVE + medals.FILE_SIZE + 0x2D98, last)])
        self.assertEqual([cafe(*p) for p in ((0, 0), (1, 0), (1, 1), (2, 0), (3, 0), (4, 0))],
                         [(n, 6) for n in range(1, 7)])
        self.assertEqual((cafe(0, 0, 1), cafe(4, 1, 1)), ((1, 7), (7, 7)))
        self.assertIsNone(cafe(4, 1))
        self.assertEqual(cafe(2, 1), (4, 6))    # the half is left over from the turnips

    def test_the_shop(self):
        def at(step, category):
            return memory(V.SHOP_SCENE, [
                (V.SAVE, SAVE), (SCENE + shop.CATEGORY, category), (SCENE + shop.SHELVES + 4 * category, A),
                (A + shop.PAGE, 5), (A + shop.PLACE, 1), (A + shop.ON_SHELF, B), (B + shop.COUNT, 3)],
                [(SCENE + shop.STEP, step), (V.SHOP_SHELVES + 3 * 5 + 1, 16)])
        choosing, shelves = at(2, 1), at(0xB, 2)
        self.assertEqual(shop.at(choosing), (shop.MUSIC, None, None, None, None, None))
        self.assertEqual(shop.at(shelves), (shop.GAMES, 5, 1, 3, 16, shop.SECRET))
        self.assertIsNone(shop.at(at(6, 2)))

    def test_the_museum(self):
        def at_museum(row, at, step=1):
            found = museum.exhibit(memory(
                V.MUSEUM_SCENE, [(SCENE + 0xB0, row), (SCENE + 0xBC, at)], [(SCENE + 0xAC, step)]))
            return found and (found.place + 1, found.count)
        # the rows are the game file's own: four games, a gate, five games
        self.assertEqual((at_museum(0, 3), at_museum(2, 0), at_museum(9, 4)), ((4, 4), (1, 1), (5, 5)))
        self.assertEqual(at_museum(2, 3), (1, 1))  # from a longer row
        self.assertIsNone(at_museum(0, 3, 4))      # a game is open
        self.assertIsNone(at_museum(0x1D, 0))

    def test_badges_and_mascots(self):
        for kind, size, column, row in ((V.BADGE_SCENE, V.BADGE_GRID, 0x104, 0x108),
                                        (V.MASCOT_SCENE, V.MASCOT_GRID, 0x100, 0x104)):
            grid = [(size, 5), (size + 4, 4)]
            self.assertEqual(self.at(kind, grid + [(SCENE + column, 2), (SCENE + row, 1)]), (8, 20))
            self.assertEqual(self.at(kind, grid + [(SCENE + column, 4), (SCENE + row, 3)]), (20, 20))

    def test_memories(self):
        self.assertEqual(self.at(V.MEMORIES_SCENE, [(SCENE + 0xB0, 2)]), (3, 3))

    def test_challenge_land(self):
        def entrance(campaign, step=3):
            return self.at(V.CHALLENGE_SCENE, (), [(SCENE + 0xF4, step), (SCENE + 0xF7, campaign)])
        self.assertEqual((entrance(1), entrance(0), entrance(0, 0x22)), ((1, 2), (2, 2), None))

    def test_the_wheel_counts_only_what_it_stops_at(self):
        def wheel(world, at, numbers=(7, 3, 9, 4), still_closed=(3,)):
            return cursor.challenge(memory(V.CHALLENGE_SCENE, [
                (SCENE + 0x310, A), (V.CHALLENGE_LISTS, B), (A + 0x14 + 4 * world, at),
                (B + 0x7B28 + 4 * world, len(numbers))], [
                (A + 0x24, world),
                *((B + 0x7B34 + 0x28 * world + n, number) for n, number in enumerate(numbers)),
                *((A + 0x26 + number, 1) for number in numbers if number not in still_closed)]))
        self.assertEqual((wheel(0, 0), wheel(1, 2), wheel(2, 3)), ((1, 3), (2, 3), (3, 3)))
        self.assertIsNone(wheel(0, 1))      # it never stops there
        self.assertIsNone(wheel(3, 0))


if __name__ == "__main__":
    unittest.main()
