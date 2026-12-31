"""The game's messages with two buttons side by side ("Activate StreetPass for
this software?": "Yes", "No"): the message, then the chosen button, and the
button again each time the player moves. One with a single button is a plain
message, for the general reader."""

from game import animations
from screens.question import Question

# The animation that draws a button as chosen (made by 002B2890). The game
# looks at the first one when A is pressed (002B2FEC).
IS_CHOSEN = {"T_button_00": 2, "T_button_01": 5}


class SystemQuestion(Question):
    name = "system question"
    QUESTION, ANSWERS = "T_system_cmn_00", tuple(IS_CHOSEN)
    OTHERS = ()

    def answer(self, mem, screen, found):
        """None while a button is being pressed: neither is drawn as chosen."""
        for name, number in IS_CHOSEN.items():
            if animations.is_on(mem, screen, number):
                return name
        return None
