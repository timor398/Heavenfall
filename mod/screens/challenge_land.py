"""The entrance of Challenge Land: the Perfect Campaign or the challenges. The
wheel of challenges is challenge_list.py. The name is read from its box, which
the game writes at the press."""

import system
from game import challenge, cursor, layers
from screens.menu import Menu


class ChallengeLand(Menu):
    name = "Challenge Land"
    KIND = system.VERSION.CHALLENGE_SCENE
    BOXES = challenge.ENTRANCE

    def detect(self, mem):
        return challenge.at_entrance(mem)

    def at(self, mem):
        """(position, name), None until its box is written."""
        position = cursor.position(mem)
        box = challenge.ENTRANCE[position[0] - 1] if position else None
        name = layers.box_words(mem, (box,)).get(box) if box else None
        return (position, name) if name else None

    def parts(self, mem, ctx, at):
        position, name = at
        return [name] + ctx.position(*position)
