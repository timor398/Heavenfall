"""The game list: the lands with their games, the gates, the towers, and the
signs to the other world. Says the land when that changed, the name, the result,
the Skill Star if won, the place in its row, then the rest of its page. In a land the player comes to
for the first time only the land is said: someone there talks first."""

import system
from game import cursor, places
from screens.menu import Menu
from screens.parts import part, won
from settings import DESCRIPTION, HIGH_SCORE
from strings import local


def is_new(at):
    """Is this a game or gate in a land whose talk is still to come?"""
    return at.kind in (places.GAME, places.GATE) and not at.opened


class GameList(Menu):
    name = "game list"
    KIND = system.VERSION.LIST_SCENE
    BOXES = ("titleT_game1", "titleT_game2", "explainT_game", "explainT_gate", "record_scoreT",
             "T_gate_top", "T_gate_difficulty", "T_gate_cost", "towerT", "stageT",
             # the touch wheel beside the open map: the lands around this one, which Up and Down go to
             "T_bar_00", "T_bar_01", "T_bar_02", "T_bar_03", "T_bar_04", "T_bar_05", "T_bar_06")

    def at(self, mem):
        return places.on_list(mem)

    def parts(self, mem, ctx, at):
        if is_new(at):
            return [places.land_name(mem, at.land)]
        words = places.words(mem, at)
        if not words.get("name"):
            return []
        position = cursor.position(mem) if at.kind != places.WAY else None
        locked = local(mem, "locked") if places.is_locked(mem, at) else ""
        medal = won(mem, at.number) if at.kind == places.GAME else []
        return [words["name"], locked] + medal + (
            ctx.position(*position) if position else []) + [
            words.get("game", ""), part(DESCRIPTION, words.get("about", "")),
            words.get("level", ""), words.get("cost", ""), part(HIGH_SCORE, words.get("score", ""))]

    def row(self, at):
        return None if is_new(at) else at.land

    def row_words(self, mem, ctx, at):
        return [places.land_name(mem, at.land)]
