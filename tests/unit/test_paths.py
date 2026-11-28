"""paths.wait_for_game: someone who never played the game in RetroArch or
Azahar hears one line, and the mod goes on once the game is found."""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod")))
import paths  # noqa: E402
from retroaccess import settings  # noqa: E402


class WaitForGameTest(unittest.TestCase):

    def test_says_once_then_finds_it(self):
        tries = iter([settings.Missing("not found\nmore"), settings.Missing("not found"), "D:/game.cci"])

        def game_file(name, accept, what):
            got = next(tries)
            if isinstance(got, BaseException):
                raise got
            return got

        real = settings.game_file
        settings.game_file = game_file
        paths.game.cache_clear()
        said, logged = [], []
        try:
            found = paths.wait_for_game(lambda: said.append(1), logged.append, every=0)
        finally:
            settings.game_file = real
            paths.game.cache_clear()
        self.assertEqual(found, "D:/game.cci")
        self.assertEqual(said, [1])
        self.assertEqual(logged, ["not found"])


if __name__ == "__main__":
    unittest.main()
