"""The map on the game list, when it opens: where the player is, and what that
land looks like. The game has no words for it, so the picture is described in
ours (data/strings/en/pictures/map.txt); the lands have the game's names.

It runs in watch(), so the list goes on being read."""

from game import places, world_map
from settings import MAP_PICTURE
from strings import local
from verticalblank.screen import Screen

# What each land looks like, by its row
EARTH = ("map_honeybee", "map_machine", "map_gate", "map_citrus", "map_donut", "map_gate",
         "map_barbershop", "map_songbird", "map_gate", "map_lush")
HEAVEN = ("map_star", "map_comet", "map_planets", "map_heaven_gate", "map_palace")
GOLDEN = "map_golden_palace"            # the last land, once heaven is complete


def looks(shown):
    """The name of our words for the land the player is at, None on the way to
    the other world."""
    if shown.row is None:
        return None
    name = (HEAVEN if shown.world else EARTH)[shown.row]
    return GOLDEN if name == HEAVEN[-1] and shown.drawn >= world_map.ALL_GOLDEN else name


class WorldMap(Screen):
    name = "map"

    def __init__(self):
        self.was_open = False

    def watch(self, mem, ctx):
        shown = world_map.shown(mem)
        opened, self.was_open = shown and not self.was_open, shown is not None
        if not opened:
            return
        place = places.way_name(mem, shown.world) if shown.row is None else places.land_name(mem, (shown.world, shown.row))
        name = looks(shown) if MAP_PICTURE.value else None
        words = (local(mem, "map_here_looks").format(place=place, looks=local(mem, name)) if name
                 else local(mem, "map_here").format(place=place))
        ctx.announce([words], "MAP %s: {}" % (tuple(shown),))
