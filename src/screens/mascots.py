"""The mascots: the name, its place and the description."""

import system
from game import collection, cursor
from game.language import game_text
from screens.menu import Menu
from screens.parts import part
from settings import DESCRIPTION
from strings import or_locked


class Mascots(Menu):
    name = "mascots"
    KIND = system.VERSION.MASCOT_SCENE
    BOXES = ("nameT", "characterT")

    def at(self, mem):
        labels = collection.mascot(mem)
        return labels and (labels, cursor.position(mem))

    def parts(self, mem, ctx, at):
        labels, position = at
        name, about = (game_text(mem, "game_info.msbt", label) for label in labels)
        # both are "???" for one the player doesn't have: once is enough
        return [or_locked(mem, name)] + (ctx.position(*position) if position else []) + ([part(DESCRIPTION, about)] if about != name else [])
