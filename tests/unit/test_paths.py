"""Finding the game file. Someone who never played the game in RetroArch or
Azahar hears one line, and the mod goes on once the game is found."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src")))
import paths  # noqa: E402
from verticalblank import settings  # noqa: E402


class WaitForGameTest(unittest.TestCase):

    def test_says_once_then_finds_it(self):
        tries = iter([settings.Missing("not found\nmore"), settings.Missing("not found"), settings.Missing("not found"),
                      settings.Missing("not found"), "D:/game.cci"])
        opened = iter([[], ["D:/mod.dll"], ["D:/gone.3ds"], ["D:/gone.3ds"]])     # the last is no version we know

        def game_file(accept, what):
            got = next(tries)
            if isinstance(got, BaseException):
                raise got
            return got

        self.addCleanup(paths.game.cache_clear)
        self.addCleanup(setattr, paths, "game_file", paths.game_file)
        self.addCleanup(setattr, paths, "open_now", paths.open_now)
        paths.game_file = game_file
        paths.open_now = lambda unreadable: next(opened)
        paths.game.cache_clear()
        said, logged = [], []
        found = paths.wait_for_game(said.append, logged.append, every=0)
        self.assertEqual(found, "D:/game.cci")
        self.assertEqual(said, [None, "D:/gone.3ds"])
        self.assertEqual(logged, ["not found", "no version this mod knows: D:/gone.3ds"])

    def test_another_game_is_not_ours(self):
        with tempfile.TemporaryDirectory() as folder:
            other = os.path.join(folder, "other.3ds")
            with open(other, "wb") as f:
                f.write(bytes(0x150) + b"CTR-P-XXXX".ljust(0x100, b"\0"))
            self.assertFalse(paths.known_version(other))
            self.assertFalse(paths.known_version(os.path.join(folder, "notes.txt")))


if __name__ == "__main__":
    unittest.main()
