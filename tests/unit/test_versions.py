"""The files with each game version's places (src/versions): every version has
all of them, and in the version whose game file is here (skipped without it) a
skip never lands in the middle of a script's instruction."""

import os
import pkgutil
import importlib
import sys
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
sys.path.insert(0, MOD)
import paths  # noqa: E402
import versions  # noqa: E402

CODE_AT = 0x100000      # where the program is in memory


def places(version):
    return {name for name in vars(version) if name.isupper()}


class VersionsTest(unittest.TestCase):

    def test_every_version_has_all_places(self):
        found = [importlib.import_module("versions." + info.name) for info in pkgutil.iter_modules(versions.__path__)]
        for version in found:
            self.assertEqual(places(version), places(found[0]), version.PRODUCT)
        self.assertEqual(len({version.PRODUCT for version in found}), len(found))

    @unittest.skipUnless(paths.have_game(), "needs the game file")
    def test_skips_land_on_an_instruction(self):
        from verticalblank.systems.n3ds import game_program
        code = game_program(paths.game())[0]
        version = versions.of(paths.game())
        for script, ends in {**version.ENDINGS, version.LESSON: (version.LESSON_RETURN,)}.items():
            at, starts = script, set()
            while at <= max(ends):
                starts.add(at)
                word = int.from_bytes(code[at - CODE_AT:at - CODE_AT + 4], "little")
                at += 4 + 4 * (word >> 10 & 15)     # the instruction, and the words it takes
            self.assertLessEqual(set(ends), starts, "%X" % script)

    @unittest.skipUnless(len(paths.games()) > 1, "needs the game file of more than one version")
    def test_a_running_game_is_told_from_the_others(self):
        from running import MARK, MARK_SIZE
        from verticalblank.systems.n3ds import game_program
        marks = {game_program(path)[0][MARK:MARK + MARK_SIZE] for path in paths.games().values()}
        self.assertEqual(len(marks), len(paths.games()))


if __name__ == "__main__":
    unittest.main()
