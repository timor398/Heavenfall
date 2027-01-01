"""Which texts the general reader (other_text.py) doesn't say now.

- A setting (BUBBLES) turns off what a rhythm game writes while it is
  played for real, and the practice lines the game says out loud. Another
  (HINTS) turns off the lines about buttons ("B Back"), TOUCH_BUTTONS the words on touch buttons ("Café"), and SAVING
  "Saving...".
  Which lines: data/quiet_lines.txt.
- PRACTICE_COUNT turns off "4 more times!" and "Clear" in a practice: by box,
  because the number is in the line.
- The parts of a menu's line that the player turned off (parts.py)."""

import paths
from game import rhythm, talk
from game.language import QuietLines
from screens.parts import off
from settings import BUBBLES, HINTS, PRACTICE_COUNT, SAVING, TOUCH_BUTTONS

# Never said: "You", the marker over the player's character in group games,
# which is only there to find it by eye; "Fin.", Blue Birds' end card, when the
# end is clear by ear.
NEVER = {"T_icon_you", "T_fin"}
# When a line in data/quiet_lines.txt is quiet: always, or while its setting is off
WHEN = {"never": None, BUBBLES.name: BUBBLES, HINTS.name: HINTS,
        TOUCH_BUTTONS.name: TOUCH_BUTTONS, SAVING.name: SAVING}


class LeftOut:
    def __init__(self, parts):
        """parts: box name -> which part it is (parts.py)."""
        self.parts = parts
        self.quiet = QuietLines(paths.QUIET_LINES)

    def check(self, ctx, name):
        """Log the lines of the file that can't be used. name: of the reader."""
        for when in set(self.quiet.labels) - set(WHEN):
            ctx.log("%s: quiet_lines.txt: unknown word %r, so these are read: %s" % (
                name, when, " ".join(self.quiet.labels[when])))

    def now(self, mem):
        """(the boxes, the lines) not said now."""
        boxes, lines = NEVER | talk.boxes(mem) | off(self.parts), set()
        for when, setting in WHEN.items():
            if setting is None or not setting.value:
                lines |= self.quiet.get(mem, when)
        if not BUBBLES.value and rhythm.playing(mem):
            boxes |= rhythm.BUBBLES
        if not PRACTICE_COUNT.value:
            boxes |= rhythm.PRACTICE_COUNT | (rhythm.PRACTICE_CLEAR if rhythm.practicing(mem) else set())
        return boxes, lines
