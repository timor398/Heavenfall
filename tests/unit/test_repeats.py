"""The repeats of a held key (repeats.py, repeat_hook.py)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
from repeat_hook import CONTROL, INSERT, Gate  # noqa: E402
from repeats import Repeats, hook_command  # noqa: E402

X, Z = 0x58, 0x5A


class GateTests(unittest.TestCase):
    def setUp(self):
        self.gate, self.front = Gate([X, CONTROL, INSERT]), True

    def take(self, code, down=True):
        return self.gate.take(code, down, lambda: self.front)

    def test_only_the_repeats(self):
        self.assertEqual([self.take(X), self.take(X), self.take(X, False)], [True, True, False])
        self.assertEqual([self.take(X), self.take(X)], [False, True])       # pressed again, then held

    def test_another_key_interrupts(self):
        self.assertEqual([self.take(Z), self.take(Z), self.take(Z, False)], [False, True, False])

    def test_never_modifiers_or_the_screen_readers_keys(self):
        self.assertEqual([self.take(CONTROL), self.take(INSERT)], [False, False])

    def test_only_with_the_emulator_in_front(self):
        self.front = False
        self.assertFalse(self.take(X))


class ProcessTests(unittest.TestCase):
    """The real process and hook, for a program that isn't there: it takes no key."""

    def setUp(self):
        self.logged = []
        self.repeats = Repeats(hook_command() + ["no such emulator.exe"])
        self.addCleanup(self.repeats.stop, self.logged.append)

    def test_on_off_and_it_ends_with_the_mod(self):
        for wanted in (True, False, True):
            self.repeats.keep(wanted, self.logged.append)
        process = self.repeats.process
        self.assertIsNone(process.poll())
        self.repeats.stop(self.logged.append)
        self.assertEqual((process.wait(timeout=5), self.logged), (0, []))

    def test_a_new_one_after_it_was_lost(self):
        self.repeats.start(self.logged.append)
        self.repeats.process.kill()
        self.repeats.process.wait(timeout=5)
        self.repeats.keep(True, self.logged.append)
        self.assertIn("gone", self.logged[0])
        self.repeats.keep(False, self.logged.append)
        process = self.repeats.process
        self.assertIsNone(process.poll())
        self.repeats.stop(self.logged.append)
        self.assertEqual(process.wait(timeout=5), 0)


if __name__ == "__main__":
    unittest.main()
