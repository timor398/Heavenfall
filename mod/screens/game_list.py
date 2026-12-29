"""The game list: the lands with their games, the gates, the towers, and the
signs to the other world. Says the land when that changed, the name, the result,
the Skill Star if won, the place in its row, then the rest of its page."""

import system
from game import cursor, medals, places
from screens.menu import Menu
from words import local


def rating(mem, place):
    """Our words for the result of a rhythm game, "" for other places."""
    name = medals.rating(mem, place.number) if place.kind == places.GAME else None
    return local(mem, name) if name else ""


class GameList(Menu):
    name = "game list"
    KIND = system.VERSION.LIST_SCENE
    BOXES = ("titleT_game1", "titleT_game2", "explainT_game", "explainT_gate", "record_scoreT",
             "T_gate_top", "T_gate_difficulty", "T_gate_cost", "towerT", "stageT")

    def at(self, mem):
        return places.on_list(mem)

    def parts(self, mem, ctx, at):
        words = places.words(mem, at)
        if not words.get("name"):
            return []
        position = cursor.position(mem) if at.kind != places.WAY else None
        new_land = at.land and (self.last is None or self.last.land != at.land)
        return ([places.land_name(mem, at.land)] if new_land else []) + [
            words["name"], rating(mem, at), words.get("star", "")] + (ctx.position(*position) if position else []) + [
            words.get(what, "") for what in ("game", "level", "cost", "about", "score")]
