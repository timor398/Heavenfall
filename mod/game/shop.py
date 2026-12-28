"""The shop: what the player is at, its words and what it costs. No speech
here. docs/memory-map.md, "The shop".

A move changes the place at once, but coming to another shelf the game writes
the name only after the slide. So the words are looked up by number in the
game's own tables, as its own code does (0018C294)."""

from collections import namedtuple

import system
from game import collection, medals, places, scene
from game.language import game_text

V = system.VERSION
KIND = V.SHOP_SCENE
STEP, CATEGORY, SHELVES = 0xA4, 0xA8, 0xAC  # in the scene; at SHELVES a pointer per category
ENTERING, CHOOSING = {0, 1}, 2              # the steps: before, and while choosing a category
PAGE, PLACE = 0x18, 0x1C                    # in a category's shelves: which shelf, which thing on it
ON_SHELF, COUNT = 0x20, 0xC                 # the shelf itself, and in it how many things it holds
ITEMS, MUSIC, GAMES = range(3)
# By category: the step while the player is at its shelves (00164714), the
# money that counts there, where the file has a byte per thing, its labels.
Category = namedtuple("Category", "step money states label")
CATEGORIES = (Category(5, "coins", 0x2DF8, "item"), Category(8, "coins", 0x2EFC, "music"),
              Category(0xB, "flow_balls", 0x2FFC, "game"))
SECRET, FOR_SALE, SOLD = "question", "for sale", "soldout"      # the first and last are in the game's labels
STATES = {0: SECRET, 1: FOR_SALE, 2: FOR_SALE, 3: SOLD, 4: SOLD, 5: SOLD}   # by the byte in the file

MONEY = {"moneyT": "coins", "noriT": "flow_balls"}      # the boxes with what the player has
SOLD_SIGN = "soldout"                       # the boxes over each sold thing on the shelf: soldout03T

COFFEE, BONUS = "coffee.msbt", "bonus.msbt"
GAMES_SIZE, GAMES_NUMBER, GAMES_PRICE, GAMES_ON_SHELF, GAME_COUNT = 0xC, 4, 8, 3, 18    # in SHOP_GAMES
ITEM_SIZE, ITEM_NAME, ITEM_PRICE, ITEM_MUSIC = 0x18, 4, 0x10, 0x14  # in SHOP_ITEMS, by game
MUSIC_PRICE = 0x14                          # in SHOP_MUSIC
GAME_IN_TEXT = (1, 0xD)                     # the code in a text that stands for a game's name

# thing None: choosing a category. state: one of STATES, None if we don't know it.
Goods = namedtuple("Goods", "category shelf place count thing state")


def entering(mem):
    here = scene.current(mem, KIND)
    return here is not None and mem.u8(here + STEP) in ENTERING


def at(mem):
    """The Goods the player is at, None when neither choosing a category nor
    at the shelves."""
    here, played = scene.current(mem, KIND), medals.file(mem)
    if here is None or played is None:
        return None
    category, step = mem.u32(here + CATEGORY), mem.u8(here + STEP)
    if category >= len(CATEGORIES):
        return None
    if step == CHOOSING:
        return Goods(category, None, None, None, None, None)
    if step != CATEGORIES[category].step:
        return None
    shelves = mem.pointer(here + SHELVES + 4 * category)
    on = mem.pointer(shelves + ON_SHELF) if shelves else None
    if on is None:
        return None
    shelf, place, count = mem.u32(shelves + PAGE), mem.u32(shelves + PLACE), mem.u32(on + COUNT)
    if category == GAMES:
        thing = mem.u8(V.SHOP_SHELVES + GAMES_ON_SHELF * shelf + place)
    else:
        thing = collection.game_at(mem, shelf, place)
        count = mem.u32(collection.row_address(shelf))      # the shelf has the one before until it slid
    state = STATES.get(mem.u8(played + CATEGORIES[category].states + thing))
    return Goods(category, shelf, place, count, thing, state)


def shelf_name(mem, goods):
    """The name of a shelf of items or music: the land its games are from."""
    return collection.row_name(mem, goods.shelf)


def shelf_place(goods):
    """(which shelf from 1, of how many) of the rhythm games, which have no names."""
    return goods.shelf + 1, GAME_COUNT // GAMES_ON_SHELF


def for_sale(mem, goods):
    """(name, price, description) of a thing that can be bought."""
    if goods.category == GAMES:
        row = V.SHOP_GAMES + GAMES_SIZE * goods.thing
        game = V.GAME_TABLE + places.GAME_SIZE * mem.u8(row + GAMES_NUMBER)
        return (places.words_at(mem, game + places.GAME_NAME), mem.u32(row + GAMES_PRICE),
                places.words_at(mem, game + places.GAME_ABOUT))
    row, title = V.SHOP_ITEMS + ITEM_SIZE * goods.thing, collection.title(mem, goods.thing)
    if goods.category == ITEMS:
        name, price = places.words_at(mem, row + ITEM_NAME, BONUS), mem.u32(row + ITEM_PRICE)
    else:
        name, price = title, mem.u32(V.SHOP_MUSIC + ITEM_SIZE * mem.uint(row + ITEM_MUSIC, 2) + MUSIC_PRICE)
    about = "shop_explain_display_" + CATEGORIES[goods.category].label
    return name, price, game_text(mem, COFFEE, about, {GAME_IN_TEXT: title})


def words(mem, goods):
    """(name, price or None, description); None for a state we don't know."""
    if goods.thing is None:
        label = CATEGORIES[goods.category].label
        return game_text(mem, COFFEE, "shop_category_" + label), None, game_text(mem, COFFEE, "shop_explain_" + label)
    if goods.state is None:
        return None
    if goods.state == FOR_SALE:
        return for_sale(mem, goods)
    return (game_text(mem, COFFEE, "shop_item_%s_name" % goods.state), None,
            game_text(mem, COFFEE, "shop_explain_item_" + goods.state))
