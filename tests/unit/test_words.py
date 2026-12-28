"""data/words.tsv against the code: every name has a line in every language
the game has, every line is used."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
import paths  # noqa: E402
from game import medals, messages, results  # noqa: E402
from retroaccess.wordcheck import problems  # noqa: E402
from screens import everything  # noqa: E402

# Said with words.local: one line per language
LOCAL = (set(everything.ON_CHANGE.values()) | set(medals.RATINGS.values())
         | {name for _pane, name in results.GRADES})
NAMES = ["%s_%s" % (name, language) for name in LOCAL for language in messages.FOLDERS.values()]


class WordsFile(unittest.TestCase):
    def test_words_fit_the_code(self):
        self.assertEqual(problems(paths.WORDS, paths.MOD, wanted=NAMES, built=("glyph_",)), [])


if __name__ == "__main__":
    unittest.main()
