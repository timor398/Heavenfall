"""The StreetPass list: what is said of a person, and that a move is never
said with the words of the one before."""

import types
import unittest
from unittest import mock

from made_up import HAVE_GAME

if HAVE_GAME:
    from game import street_pass
    from screens.street_pass import StreetPass

    DIETER = street_pass.Person("StreetPass List", (1, 2), True, True, "Dieter", "Flow", "30", "Favorite Rhythm Game", "Freeze Frame")
    BOONDOG = DIETER._replace(position=(2, 2), new=False, reward=False, name="Boondog", flow="25", game="Air Rally")


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class StreetPassTests(unittest.TestCase):
    def test_the_words_of_a_person(self):
        ctx = types.SimpleNamespace(position=lambda place, count: ["%d of %d" % (place, count)])
        with mock.patch("screens.street_pass.local", lambda mem, name: name), \
                mock.patch.object(street_pass, "reward_word", lambda mem: "Reward"):
            dieter, boondog = (StreetPass().parts(None, ctx, each) for each in (DIETER, BOONDOG))
        self.assertEqual([part for part in boondog if part][:2], ["Boondog", "2 of 2"])
        self.assertEqual(dieter,
                         ["Dieter", "new", "Reward", "1 of 2", "Flow 30", "Favorite Rhythm Game", "Freeze Frame"])

    def test_a_half_changed_place_is_left_out(self):
        screen, seen = StreetPass(), []
        for each in (DIETER, DIETER, DIETER._replace(position=(2, 2)), BOONDOG, BOONDOG):
            seen.append(screen.whole.update(each))
        self.assertEqual(seen, [None, DIETER, None, None, BOONDOG])


if __name__ == "__main__":
    unittest.main()
