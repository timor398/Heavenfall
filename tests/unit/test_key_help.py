"""What Control+F1 says of the game's own buttons."""

import unittest
from unittest import mock

import keys


class GameControls(unittest.TestCase):
    def test_only_the_hints_that_show_each_once(self):
        shown = {(1, "T_name"): "Karate Man", (2, "T_x"): "X: Play game", (2, "T_x2"): "X: Play game",
                 (2, "T_a"): "A: Practice"}
        with mock.patch.object(keys.HINTS, "get", lambda mem, when: {"X: Play game", "A: Practice", "B Back"}), \
                mock.patch.object(keys.layers, "Texts") as texts:
            texts.return_value.read.return_value = shown
            self.assertEqual(keys.game_controls(None), ["X: Play game", "A: Practice"])


if __name__ == "__main__":
    unittest.main()
