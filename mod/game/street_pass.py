"""The StreetPass Terrace (docs/memory-map.md, "StreetPass Terrace"): the list
of people to have a duel with. No speech here."""

from collections import namedtuple

import system
from game import layers, places, scene
from game.language import game_text

KIND = system.VERSION.STREET_PASS_SCENE
LISTED, STEP, LIST = 0xA8, 0xB0, 2          # in the scene: the list; what goes on, LIST the choosing
SCREEN = 4                                  # in the list: its upper screen
CHOSEN, SHOWN, END = 0x2140, 0x2164, 0x2168     # in the list: the place, and pointers to all shown, 4 bytes each
TITLE = "c_nameT"
WORDS = ("T_name", "T_text00", "T_score", "T_text01", "T_gametitle")
NEW, CHEST = "new_02", "muscleU_present_07"     # pictures beside the chosen one, who is always in row 02

# title: "StreetPass List". position: (place, how many). The rest is about the
# chosen person, with the game's label before what it says. new: never had a
# duel with; reward: there is one to win.
Person = namedtuple("Person", "title position new reward name flow_label flow game_label game")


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
    upper = mem.u32(people + SCREEN)
    boxes = layers.TREES.get(mem, upper, (NEW, CHEST))[0]
    return Person(words[TITLE], position, layers.shows(mem, boxes[NEW]), layers.shows(mem, boxes[CHEST]),
                  *(words[box] for box in WORDS))


def reward_word(mem):
    """The game's "Reward", from the epilogue's page: the chest has no word of its own."""
    return game_text(mem, places.LAYOUT, "epilogue_commonD_T_comment_00")
