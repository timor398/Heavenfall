"""The StreetPass Terrace (docs/memory-map.md, "StreetPass Terrace"): the list
of people to have a duel with. No speech here."""

from collections import namedtuple

import system
from game import layers, scene

KIND = system.VERSION.STREET_PASS_SCENE
LISTED, STEP, LIST = 0xA8, 0xB0, 2          # in the scene: the list; what goes on, LIST the choosing
CHOSEN, SHOWN, END = 0x2140, 0x2164, 0x2168     # in the list: the place, and pointers to all shown, 4 bytes each
TITLE = "c_nameT"
WORDS = ("T_name", "T_text00", "T_score", "T_text01", "T_gametitle")

# title: "StreetPass List". position: (place, how many). The rest is about the
# chosen person, with the game's label before what it says.
Person = namedtuple("Person", "title position name flow_label flow game_label game")


def listing(mem):
    """Is the list up?"""
    here = scene.current(mem, KIND)
    return here is not None and mem.u8(here + STEP) == LIST


def chosen(mem):
    """The Person chosen on the list, None while it isn't up or has no words yet."""
    if not listing(mem):
        return None
    people = mem.u32(scene.current(mem, KIND) + LISTED)
    position = mem.u32(people + CHOSEN) + 1, (mem.u32(people + END) - mem.u32(people + SHOWN)) // 4
    words = layers.box_words(mem, (TITLE,) + WORDS)
    if len(words) <= len(WORDS):        # still coming in
        return None
    return Person(words[TITLE], position, *(words[box] for box in WORDS))
