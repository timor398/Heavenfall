"""The memories: the films to watch again. The name, its place and the
description."""

import system
from game import collection, cursor
from game.language import game_text
from screens.menu import Menu


class Memories(Menu):
    name = "memories"
    KIND = system.VERSION.MEMORIES_SCENE
    BOXES = ("titleT_game1", "movieT")

    def at(self, mem):
        labels = collection.memory(mem)
        return labels and (labels, cursor.position(mem))

    def parts(self, mem, ctx, at):
        (name, about), position = at
        return ([game_text(mem, collection.COFFEE, name)] + (ctx.position(*position) if position else [])
                + [game_text(mem, collection.COFFEE, about)])
