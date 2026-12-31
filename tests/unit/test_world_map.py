"""What is said of the map on the game list: only the land the player is at."""

import os
import sys
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    from game.world_map import Shown
    from screens import world_map


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class WorldMapTest(unittest.TestCase):
    def test_only_where_the_player_is(self):
        self.assertEqual(world_map.looks(Shown(0, 5, 10)), "map_gate")
        self.assertEqual(world_map.looks(Shown(0, 9, 10)), "map_lush")
        self.assertEqual(world_map.looks(Shown(1, 0, 4)), "map_star")
        self.assertIsNone(world_map.looks(Shown(1, None, 0)))       # on the way there

    def test_the_palace_turns_golden(self):
        self.assertEqual(world_map.looks(Shown(1, 4, 4)), "map_palace")
        self.assertEqual(world_map.looks(Shown(1, 4, 5)), "map_golden_palace")
        self.assertEqual(world_map.looks(Shown(1, 3, 5)), "map_heaven_gate")
