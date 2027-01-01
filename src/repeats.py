"""Keeps the repeats of a held key from the screen reader, only while Charging
Chicken's timer is spoken (cues/charging_chicken.py). Windows sends a held key
again and again, and NVDA stops talking at each one, so only the first number
was heard. A new press and letting go always go through, so a key still
interrupts speech, and the emulator sees the key as held all the time.

Every key of the computer waits for a keyboard hook's answer, so the hook is in
a small process of its own (repeat_hook.py), is there only while the timer
counts, and goes when the mod stops, also when that crashes: its input closes."""

import os
import subprocess
import sys
import threading

PROGRAM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "repeat_hook.py")


def hook_command():
    """The exe holds the file as a module; from the code it is started by its
    path, because -I doesn't find the mod's own modules."""
    return [sys.executable, "-I", "-m", "repeat_hook"] if getattr(sys, "frozen", False) else [
        sys.executable, "-I", PROGRAM]


def pass_on(output, log):
    """A thread's work. It gets no more than the output: nothing may keep the
    process's input open once the mod lets go of it."""
    with output:
        for line in output:
            log("held key: " + line.rstrip())


class Repeats:
    def __init__(self, command=None):
        self.command = command or hook_command()
        self.process = None
        self.active = False

    def start(self, log):
        """The process, without a hook yet. Early, so that it is ready when
        the timer starts."""
        if self.process is None:
            self.process = subprocess.Popen(
                self.command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                creationflags=subprocess.CREATE_NO_WINDOW | subprocess.HIGH_PRIORITY_CLASS)
            threading.Thread(target=pass_on, args=(self.process.stdout, log), daemon=True).start()

    def keep(self, wanted, log):
        """Keep them from the screen reader, or no longer."""
        if wanted == self.active:
            return
        self.active = wanted
        self.start(log)
        try:
            self.process.stdin.write("on\n" if wanted else "off\n")
            self.process.stdin.flush()
        except OSError as e:
            log("held key: its process is gone (%s), a new one at the next change" % e)
            self.stop(log)
            self.active = wanted        # so that it isn't started again at every poll

    def stop(self, log):
        """End the process; its hook goes with it."""
        if self.process:
            try:
                self.process.stdin.close()
            except OSError as e:
                log("held key: its process had stopped (%s)" % e)
            self.process, self.active = None, False
