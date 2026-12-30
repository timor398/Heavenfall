"""The badges: the badge, or how to get it, and its place."""

import system
from game import collection, cursor
from game.language import game_text
from screens.menu import Menu
from strings import or_locked


class Badges(Menu):
    name = "badges"
    KIND = system.VERSION.BADGE_SCENE
    BOXES = ("badgeT",)

    def at(self, mem):
        label = collection.badge(mem)
        return label and (label, cursor.position(mem))

    def parts(self, mem, ctx, at):
        label, position = at
        return [or_locked(mem, game_text(mem, "game_info.msbt", label))] + (ctx.position(*position) if position else [])
