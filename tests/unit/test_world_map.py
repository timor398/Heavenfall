"""What is said of the map on the game list: only what is drawn already."""

import os
import sys
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    from game.world_map import Shown
    from screens import world_map


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class WorldMapTest(unittest.TestCase):

    def said(self, world, drawn):
        shown = Shown(world, 0, drawn)
        return [name for _row, name in world_map.lands(shown)], world_map.above(shown)

    def test_the_lands_behind_the_clouds_are_left_out(self):
        self.assertEqual(self.said(0, 0), (["map_honeybee"], world_map.CLOUDS))
        self.assertEqual(self.said(0, 3), (["map_honeybee", "map_machine", "map_gate", "map_citrus"], world_map.CLOUDS))
        self.assertEqual(self.said(0, 9), (list(world_map.EARTH), None))
        self.assertEqual(self.said(0, 10), (list(world_map.EARTH), world_map.RAINBOW))

    def test_heaven(self):
        self.assertEqual(self.said(1, 0), (["map_star"], None))
        self.assertEqual(self.said(1, 3), (list(world_map.HEAVEN[:4]), world_map.DARK_PALACE))
        self.assertEqual(self.said(1, 4), (list(world_map.HEAVEN), None))
        self.assertEqual(self.said(1, 5), (list(world_map.HEAVEN[:4]) + ["map_golden_palace"], None))
