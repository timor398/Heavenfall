"""What a StreetPass duel gave: the numbers with what their pictures show."""

import struct
import unittest

from made_up import A, B, C, HAVE_GAME, Memory

if HAVE_GAME:
    from game import animations, reward
    from strings import amount


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class RewardTests(unittest.TestCase):
    def counted(self, frame, box="T_value00", kind=None):
        """Two pictures: the first with this frame, the second a coin."""
        memory = Memory(0)
        first, second = C, C + 0x100
        memory.put((A, kind or reward.KIND), (A + animations.LIST, B), (A + animations.COUNT, 5),
                   (B + 4, first), (B + 8, second),
                   (first + animations.FRAME, struct.unpack("<I", struct.pack("<f", frame))[0]),
                   (second + animations.FRAME, 0))
        return reward.counted(memory.now(), A, box)

    def test_each_picture(self):
        self.assertEqual([self.counted(frame) for frame in (0.0, 1.0, 2.0, 3.0)],
                         ["coins", "turnips", "gold_turnips", "silver_turnips"])

    def test_each_number_has_its_own_picture(self):
        self.assertEqual(self.counted(2.0, "T_value01"), "coins")

    def test_nothing_elsewhere(self):
        self.assertIsNone(self.counted(2.0, "T_reward"))
        self.assertIsNone(self.counted(2.0, kind=reward.KIND + 4))


if __name__ == "__main__":
    unittest.main()
