"""The memories: the films to watch again. The name, its place and the
description."""

import system
from game import collection, cursor, places
from game.language import game_text
from screens.menu import Menu
from screens.parts import part
from settings import DESCRIPTION
from strings import or_locked


class Memories(Menu):
    name = "memories"
    KIND = system.VERSION.MEMORIES_SCENE
    BOXES = ("titleT_game1", "movieT")

    def at(self, mem):
        labels = collection.memory(mem)
        return labels and (labels, cursor.position(mem))

    def parts(self, mem, ctx, at):
        (name, about), position = at
        return ([or_locked(mem, game_text(mem, places.COFFEE, name))] + (ctx.position(*position) if position else [])
                + [part(DESCRIPTION, game_text(mem, places.COFFEE, about))])
