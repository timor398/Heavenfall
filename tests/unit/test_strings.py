"""data/strings against the code: every name has a line in every language the
game has, or one line for all of them; every line is used. And the kit's words
(settings, key help) come in the language being played."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
import main  # noqa: E402
import paths  # noqa: E402
from game import cafe, goat, medals, messages, panes, results, shop  # noqa: E402
from game.language import LANGUAGE, QuietLines, plain  # noqa: E402
from verticalblank.actions import strings_for  # noqa: E402
from verticalblank.stringcheck import problems  # noqa: E402
from screens import left_out, other_text  # noqa: E402
from screens.goat import GoatRest  # noqa: E402
from strings import COUNTED, FILES, STRINGS  # noqa: E402

TRANSLATED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "translated")
LANGUAGES = list(messages.FOLDERS.values())
ABOUT_THE_MOD = {name for name in STRINGS.kit["en"] if name.startswith("mod_")}
# Said with strings.local, or by the kit through STRINGS
NAMES = (ABOUT_THE_MOD | set(other_text.ON_CHANGE.values()) | set(medals.RATINGS.values())
         | {name for _pane, name in results.GRADES}
         | {name + one for name in COUNTED for one in ("", "_one")} | {"you_have", "shelf", "locked", "waiting_for_game"}
         | set(GoatRest.BUTTONS.values())
         | set(strings_for(main.KEYS)) | set(main.MENU.strings()))


class BeforeTheGame(unittest.TestCase):
    """The language of Windows, until the game's is known."""

    def test_what_is_said_at_the_start(self):
        self.addCleanup(setattr, LANGUAGE, "last", LANGUAGE.last)
        self.addCleanup(setattr, STRINGS, "windows", STRINGS.windows)
        LANGUAGE.last, STRINGS.windows = None, "de"
        self.assertEqual(STRINGS["mod_running"].format(mod="Mod"), "Mod läuft schon")
        LANGUAGE.last = "FR"
        self.assertEqual(STRINGS["mod_running"].format(mod="Mod"), "Mod est déjà lancé")


class WordsFile(unittest.TestCase):
    def test_a_file_for_every_language_of_the_game(self):
        self.assertEqual(sorted(FILES), sorted(LANGUAGES))
        self.assertEqual(sorted(STRINGS.mod), sorted(["all", *FILES.values()]))

    def test_words_fit_the_code(self):
        self.assertEqual(problems(
            paths.STRINGS, paths.MOD, wanted=NAMES, built=("glyph_",), translated=TRANSLATED), [])

    @unittest.skipUnless(paths.have_game(), "needs the game")
    def test_every_picture_in_the_games_texts_has_a_name(self):
        self.addCleanup(setattr, LANGUAGE, "last", LANGUAGE.last)
        nameless = set()
        for (language, _part, _label), raw in messages.all_texts().items():
            LANGUAGE.last = language
            units = [unit for (unit,) in struct.iter_unpack("<H", raw[:len(raw) // 2 * 2])]
            at = 0
            while at < len(units):
                code = panes.code_length(units, at)
                if not code and 0xE000 <= units[at] <= 0xF8FF and not STRINGS.sign("glyph_%04x" % units[at]):
                    nameless.add("%04x" % units[at])
                at += code or 1
        self.assertEqual(nameless, set())

    @unittest.skipUnless(paths.have_game(), "needs the game")
    def test_the_lines_left_unsaid_are_the_games(self):
        quiet = QuietLines(paths.QUIET_LINES).labels
        self.assertEqual(set(quiet), set(left_out.WHEN))
        labels = [label for some in quiet.values() for label in some]
        for language in LANGUAGES:
            for label in labels:
                self.assertTrue(plain(messages.by_label(language, label)), (language, label))
        self.addCleanup(setattr, LANGUAGE, "last", LANGUAGE.last)
        LANGUAGE.last = "EN"
        said = {plain(messages.by_label("EN", label)) for label in labels}
        self.assertLessEqual({"Saving...", "X: Play game", "A: Practice", "B Exit Café", "B Back"}, said)     # as the text boxes read

    @unittest.skipUnless(paths.have_game(), "needs the game")
    def test_no_other_line_reads_like_a_hint(self):
        # lines are left out by their words, so a practice line with the same words would go too
        self.addCleanup(setattr, LANGUAGE, "last", LANGUAGE.last)
        quiet = QuietLines(paths.QUIET_LINES).labels
        hints = quiet["hints"] + quiet["touch_buttons"] + quiet["saving"]
        words = {}
        for language in LANGUAGES:
            LANGUAGE.last = language
            words[language] = {plain(messages.by_label(language, label)) for label in hints}
        same = set()
        for (language, _part, label), raw in messages.all_texts().items():
            LANGUAGE.last = language
            if label not in hints and plain(raw) in words[language]:
                same.add((language, label))
        self.assertEqual(same, set())

    def test_what_the_game_counts_has_words(self):
        used = {category.money for category in shop.CATEGORIES} | set(cafe.COUNTERS.values()) | set(goat.AMMO)
        self.assertEqual(used, set(COUNTED))

    def test_the_kits_words_follow_the_language(self):
        self.addCleanup(setattr, LANGUAGE, "last", LANGUAGE.last)
        for language, on in (("FR", "activé"), ("EN", "on"), ("GE", "an")):
            LANGUAGE.last = language
            self.assertEqual(STRINGS["setting_on"], on)
            self.assertEqual(STRINGS["setting_percent"], "{number}%")
        self.assertEqual(STRINGS["mod_error"], "Mod-Fehler in {part}")


if __name__ == "__main__":
    unittest.main()
