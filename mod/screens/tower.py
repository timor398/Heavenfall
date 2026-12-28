"""A tower: its five games, one on each floor. Says the name, the result, the
Skill Star if won, the floor, then the rest of the game's page."""

import system
from game import cursor, medals, places
from screens.menu import Menu
from words import local


class Tower(Menu):
    name = "tower"
    KIND = system.VERSION.TOWER_SCENE
    BOXES = ("titleT", "explainT", "record_scoreT", "practiceT")

    def at(self, mem):
        return places.in_tower(mem)

    def parts(self, mem, ctx, at):
        words = places.words(mem, at)
        if not words.get("name"):
            return []
        rating, position = medals.rating(mem, at.number), cursor.position(mem)
        return ([words["name"], local(mem, rating) if rating else "", words.get("star", "")]
                + (ctx.position(*position) if position else [])
                + [words.get(what, "") for what in ("about", "score", "no practice")])
