"""The map on the game list, when it opens: where the player is, and what the
picture shows, from the bottom up. The game has no words for it, so the
picture is described in ours (data/strings/en/pictures/map.txt); the lands have the game's names.
What is still behind the clouds is left out.

It runs in watch(), so the list goes on being read."""

from game import places, world_map
from settings import MAP_PICTURE
from strings import local, sentences
from verticalblank.screen import Screen

# What each land looks like, by its row
EARTH = ("map_honeybee", "map_machine", "map_gate", "map_citrus", "map_donut", "map_gate",
         "map_barbershop", "map_songbird", "map_gate", "map_lush")
HEAVEN = ("map_star", "map_comet", "map_planets", "map_heaven_gate", "map_palace")
GOLDEN = "map_golden_palace"            # the last land, once heaven is complete
# What is behind the lands and above them, by world: still being drawn, and complete
BEHIND = (("map_tower", "map_tower"), ("map_night_sky", "map_golden_sky"))
CLOUDS, RAINBOW, DARK_PALACE = "map_clouds", "map_rainbow", "map_dark_palace"


def lands(shown):
    """[(row, the name of our words for it)] of the lands that are drawn."""
    if not shown.world:
        return list(enumerate(EARTH[:shown.drawn + 1]))
    looks = HEAVEN[:-1] + (GOLDEN,) if shown.drawn >= world_map.WHOLE[1] else HEAVEN
    return list(enumerate(looks[:shown.drawn + 1]))


def above(shown):
    """What is drawn above the lands, as the name of our words for it, or None."""
    if shown.world:         # the palace is dark until the player gets there
        return DARK_PALACE if shown.drawn == len(HEAVEN) - 2 else None
    if shown.drawn < len(EARTH) - 1:
        return CLOUDS
    return RAINBOW if shown.drawn >= world_map.WHOLE[0] else None


class WorldMap(Screen):
    name = "map"

    def __init__(self):
        self.was_open = False

    def picture(self, mem, shown):
        whole, over = shown.drawn >= world_map.WHOLE[shown.world], above(shown)
        floor = local(mem, "map_floor")
        return ([local(mem, BEHIND[shown.world][whole])]
                + [floor.format(name=places.land_name(mem, (shown.world, row)), looks=local(mem, name))
                   for row, name in lands(shown)]
                + ([local(mem, over)] if over else []))

    def watch(self, mem, ctx):
        shown = world_map.shown(mem)
        opened, self.was_open = shown and not self.was_open, shown is not None
        if not opened:
            return
        place = places.way_name(mem, shown.world) if shown.row is None else places.land_name(mem, (shown.world, shown.row))
        ctx.announce([sentences([local(mem, "map_here").format(place=place)]
                                + (self.picture(mem, shown) if MAP_PICTURE.value else []))],
                     "MAP %s: {}" % (tuple(shown),))
