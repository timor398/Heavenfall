"""The museum: rows of games, a row for each land, gate, tower and shop shelf.
Says the name, the place in its row, and the row when that changed. The page
of a game that is opened is read as it shows."""

import system
from game import collection
from screens.menu import Menu


class Museum(Menu):
    name = "museum"
    KIND = system.VERSION.MUSEUM_SCENE
    NAME, ROW = "titleT_game1", "land_nameT"
    BOXES = (NAME, ROW)

    def at(self, mem):
        return collection.museum(mem)

    def arriving(self, mem):
        return collection.entering_museum(mem)

    def follow(self, mem, ctx):
        """The page of an opened game has a name box of its own; back from it
        the place is said again."""
        opened = collection.game_is_open(mem)
        self.rest.without = frozenset({self.ROW} if opened else self.BOXES)
        if opened:
            self.last = None
        super().follow(mem, ctx)

    def parts(self, mem, ctx, at):
        parts = [collection.exhibit_name(mem, at)] + ctx.position(at.place + 1, at.count)
        if self.last is None or self.last.row != at.row:
            parts.append(collection.row_name(mem, at.row))
        return parts
