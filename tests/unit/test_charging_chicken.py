"""The timer of Charging Chicken (cues/charging_chicken.py) on made-up memory."""

import os
import struct
import sys
import types
import unittest
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from made_up import A, B, HAVE_GAME, SCENE, Memory  # noqa: E402

if HAVE_GAME:
    import system
    from cues.charging_chicken import ChargingChicken
    from game import charging_chicken as chicken
    from game import rhythm, samples
    from settings import CHARGE_TIMER, CHARGE_TIMER_VOLUME
    from verticalblank.context import Context


class NoRepeats:
    """What the cue asks of repeats.py, without its process."""

    def __init__(self):
        self.asked = []

    def start(self, log):
        self.ask("ready")

    def keep(self, wanted, log):
        if wanted or self.asked[-1] != "ready":
            self.ask("on" if wanted else "off")

    def stop(self, log):
        self.ask("stopped")

    def ask(self, what):
        if what != "ready" or not self.asked or self.asked[-1] == "stopped":
            if self.asked[-1:] != [what]:
                self.asked.append(what)


def real(number):
    return struct.pack("<f", number)


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class ChargingChickenTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, CHARGE_TIMER, "value", CHARGE_TIMER.default)
        self.memory = Memory(chicken.KIND)
        self.memory.put((SCENE + chicken.PICTURE, A), (rhythm.SCRIPTS, B))
        self.memory.put((SCENE + chicken.STEP, chicken.CHARGING), (SCENE + chicken.BLOCKS, 16),
                        (SCENE + chicken.TIMER_ON, 1), size=1)
        self.memory.put_bytes(SCENE + chicken.FULL, real(4 * 48))
        self.memory.put_bytes(A + chicken.SCALE, real(1))

    def charge(self, ticks=range(0, 300, 3), let_go=None, step=4):
        """[(words, interrupts)] said while the button is held that long, or until
        let_go; then the scene is at that step."""
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append((words, interrupt)))
        self.repeats = NoRepeats()
        cue, ctx = ChargingChicken(self.repeats), Context(speech, lambda text: None, None)
        self.played = []
        ctx.audio = types.SimpleNamespace(ping=lambda sound, volume: self.played.append((sound, volume, self.at)))
        for tick in ticks:
            self.memory.put_bytes(B + rhythm.POSITION, real(1000 + tick))
            if let_go is None or tick < let_go:
                self.memory.put_bytes(SCENE + chicken.CHARGED, real(tick))
            else:
                self.memory.put((SCENE + chicken.STEP, step), size=1)
            self.at = tick
            cue.watch(self.memory.now(), ctx)
        return said

    def test_each_beat_once_down_to_zero(self):
        self.assertEqual(self.charge(), [(number, True) for number in "43210"])

    def test_not_while_the_button_is_not_held(self):
        self.memory.put((SCENE + chicken.STEP, 2), size=1)
        self.assertEqual(self.charge(), [])

    def test_not_when_the_player_has_to_count(self):
        self.memory.put((SCENE + chicken.TIMER_ON, 0), size=1)
        self.assertEqual(self.charge(), [])

    def test_not_once_the_number_shrank_away(self):
        self.memory.put_bytes(A + chicken.SCALE, real(0))
        self.assertEqual(self.charge(), [])

    def test_off(self):
        CHARGE_TIMER.value = "off"
        self.assertEqual((self.charge(), self.played), ([], []))

    def test_sounds_from_three_to_zero(self):
        CHARGE_TIMER.value = "sounds"
        self.assertEqual(self.charge(), [])
        files = samples.wav_files(chicken.GROUP, chicken.ARCHIVE, [s for s, _ in chicken.SOUNDS.values()])
        self.assertEqual(self.played, [(files[chicken.SOUNDS[n][0]], chicken.SOUNDS[n][1] * CHARGE_TIMER_VOLUME.level, 48 * (4 - n))
                                       for n in (3, 2, 1, 0)])

    def test_the_last_sound_stays_on_the_beat(self):
        """Also when the button is let go a little before zero."""
        CHARGE_TIMER.value = "sounds"
        self.charge(let_go=180)
        self.assertEqual([at for _, _, at in self.played], [48, 96, 144, 192])

    def test_no_last_sound_when_the_charge_is_off(self):
        CHARGE_TIMER.value = "sounds"
        self.charge(let_go=150, step=9)
        self.assertEqual([at for _, _, at in self.played], [48, 96, 144])
        self.played.clear()
        self.charge(let_go=100)
        self.assertEqual(self.played, [])

    def test_the_samples_are_the_same_in_every_version(self):
        """Their lengths: "one", "two", "three" and the low voice."""
        lengths = []
        for number in (1, 2, 3, 0):
            sample = chicken.SOUNDS[number][0]
            with wave.open(samples.wav_files(chicken.GROUP, chicken.ARCHIVE, [sample])[sample]) as sound:
                lengths.append(sound.getnframes())
        self.assertEqual(lengths, [9479, 8972, 9975, 11102])

    def test_repeats_are_kept_away_only_while_it_counts_in_speech(self):
        self.charge(let_go=150)
        self.assertEqual(self.repeats.asked, ["ready", "on", "off"])
        for setting in ("sounds", "off"):
            CHARGE_TIMER.value = setting
            self.charge()
            self.assertEqual(self.repeats.asked, ["stopped"])

    def test_repeats_are_left_alone_in_another_game(self):
        self.memory.put((SCENE, system.VERSION.SICK_BEATS_SCENE))
        self.charge()
        self.assertEqual(self.repeats.asked, ["stopped"])

    def test_another_scene(self):
        self.memory.put((SCENE, system.VERSION.SICK_BEATS_SCENE))
        self.assertEqual(self.charge(), [])


if __name__ == "__main__":
    unittest.main()
