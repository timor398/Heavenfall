"""A tower: its five games, one on each floor. Says the name, the result, the
Skill Star if won, the floor, then the rest of the game's page."""

import system
from game import cursor, places
from screens.menu import Menu
from screens.parts import part, won
from settings import DESCRIPTION, HIGH_SCORE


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
        position = cursor.position(mem)
        return ([words["name"]] + won(mem, at.number)
                + (ctx.position(*position) if position else [])
                + [part(DESCRIPTION, words["about"]), part(HIGH_SCORE, words["score"]), words.get("no practice", "")])
