"""What the player has collected, and the menus that show it: the museum, the
badges, the mascots and the memories. Which one the cursor is on, and the
game's own words for it. No speech here. docs/memory-map.md, "The words of the
other menus".

The words are looked up by number in the game's own tables, as its own code
does (00241FC8, 0024AA4C, 002424C0, 001829C4)."""

import struct
from collections import namedtuple

import system
from game import cursor, medals, places, scene
from game.language import game_text
from game.places import label_at

V = system.VERSION
COFFEE = "coffee.msbt"

# The museum. Its rows are a table, which the shop uses too: how many games a
# row has, their numbers, the label of its name, and its land on the game list
# (a gate is open when that is).
ROWS, ROW_SIZE = 0x1D, 0x1C
ROW_GAMES, ROW_NAME, ROW_WORLD, ROW_LAND = 4, 0x10, 0x14, 0x18
STEP, ROW, PLACE = 0xAC, 0xB0, 0xBC     # in the museum's scene (its update, 00198094)
ENTERING, CHOOSING, LEAVING = 0, 1, {6, 8}      # the steps; any other after CHOOSING: a game is open
GATE_ROWS = {0x68: 0, 0x69: 1, 0x6A: 2, 0x6B: 3}    # a gate's number in a row -> its game (00261ABC)
PLAYED, GATE_OPEN = 2, 5    # a game's name shows from this state on, a gate's from this state of its land

# The page of an opened game: a row of choices with a cursor of its own (step 4
# of 00198094, written by 0024166C). In the scene the cursor and the page, in the
# page which choice it has written, and whether that is a gate's second paper.
ON_PAGE, CHOICE, PAGE = 4, 0xC0, 0xA4
PAGE_HEAD, WRITTEN, SECOND_PAPER = 8, 0x38C, 0x38F
PAPER, MUSIC, EPILOGUE, PLAY = range(4)      # what a choice is
OPENS = {PAPER: 0x10, MUSIC: 0x14, EPILOGUE: 0xC}       # in the page: the picture that opens from it
# What each choice is called before the player has it: the page only shows "???"
KIND_NAMES = {PAPER: "shop_category_item", MUSIC: "museum_paper_shelf_music_play",
              EPILOGUE: "museum_paper_shelf_epilogue", PLAY: "museum_paper_shelf_game"}
OPEN, CLOSED = 0, 1                     # the animation of that picture that is at its end
ANIMATIONS = 0x10                       # of the page's head: coming in, and on with four choices
RUNS, FRAME, LENGTH = 0x14, 0x10, 8     # in an animation; the length in what its +C points to

Exhibit = namedtuple("Exhibit", "row place count number")
Choice = namedtuple("Choice", "row place at count kind")
# The opened epilogue: a card with a picture and a caption for each result the
# player had, from Try Again up. In its picture the card in front and the highest there is.
CARD, HIGHEST_CARD = 0x78, 0x79
CARDS = (("message_ngT", "rating_try_again"), ("message_okT", "rating_ok"), ("message_hiT", "rating_superb"))
Card = namedtuple("Card", "row place card count")


def row_address(row):
    return V.MUSEUM_ROWS + ROW_SIZE * row


def game_at(mem, row, place):
    """The number of the game at that place of a row."""
    return mem.uint(row_address(row) + ROW_GAMES + 2 * place, 2)


def row_name(mem, row):
    """The name of a row: its land, gate, tower or shop shelf."""
    return places.words_at(mem, row_address(row) + ROW_NAME)


def title(mem, number):
    """The name of a rhythm game, or of a gate's game, by its number in a row."""
    if number in GATE_ROWS:
        return places.words_at(mem, V.GATE_GAMES + 4 * GATE_ROWS[number])
    if number < medals.GAMES:
        return places.words_at(mem, V.GAME_TABLE + places.GAME_SIZE * number + places.GAME_NAME)
    return ""


def entering_museum(mem):
    here = scene.current(mem, V.MUSEUM_SCENE)
    return here is not None and mem.u8(here + STEP) == ENTERING


def museum(mem):
    """The Exhibit the cursor is on, None while not choosing. Coming to a
    shorter row, the game itself puts the place right only after the slide."""
    here = scene.current(mem, V.MUSEUM_SCENE)
    if here is None or mem.u8(here + STEP) != CHOOSING:
        return None
    row = mem.u32(here + ROW)
    if row >= ROWS:
        return None
    count = mem.u32(row_address(row))
    place = min(mem.u32(here + PLACE), count - 1)
    return Exhibit(row, place, count, game_at(mem, row, place))


def animation(mem, thing, number):
    return mem.u32(mem.u32(thing + ANIMATIONS) + 4 * number)


def at_end(mem, moving):
    """Is an animation on and done? (001A6C28)"""
    length = mem.uint(mem.u32(moving + 0xC) + LENGTH, 2)
    return mem.u8(moving + RUNS) != 0 and struct.unpack("<f", mem.bytes(moving + FRAME, 4))[0] == length


def written(at, four, gate):
    """(what a choice is, is it a gate's second paper), by its place on the page."""
    if not four:
        return (PLAY if at == 2 else at), False
    if gate and at in (1, 2):
        return at - 1, at == 1
    return at, False


def on_page(mem):
    """(scene, page) of an opened game that is done sliding in, or None."""
    here = scene.current(mem, V.MUSEUM_SCENE)
    if here is None or mem.u8(here + STEP) != ON_PAGE:
        return None
    page = mem.u32(here + PAGE)
    return (here, page) if at_end(mem, animation(mem, mem.u32(page + PAGE_HEAD), 0)) else None


def picture_is(mem, page, how):
    """Is what the written choice opens OPEN or CLOSED (00241148, 00241268)?
    Neither while it moves. Play Game opens nothing."""
    kind = mem.u8(page + WRITTEN)
    if kind not in OPENS:
        return how == CLOSED
    return at_end(mem, animation(mem, mem.u32(page + OPENS[kind]), how))


def is_opened(mem):
    """Is a paper, the music or the epilogue of a game's page open?"""
    found = on_page(mem)
    return found is not None and picture_is(mem, found[1], OPEN)


def card(mem):
    """The Card in front in an open epilogue, or None."""
    found = on_page(mem)
    if found is None or mem.u8(found[1] + WRITTEN) != EPILOGUE or not picture_is(mem, found[1], OPEN):
        return None
    here, page = found
    epilogue = mem.u32(page + OPENS[EPILOGUE])
    return Card(mem.u32(here + ROW), mem.u32(here + PLACE), mem.u8(epilogue + CARD), mem.u8(epilogue + HIGHEST_CARD) + 1)


def choice(mem):
    """The Choice the cursor is on in the page of an opened game. None while
    there is none, what it opens isn't closed, or its words aren't written yet."""
    found = on_page(mem)
    if found is None or not picture_is(mem, found[1], CLOSED):
        return None
    here, page = found
    row, place, at = mem.u32(here + ROW), mem.u32(here + PLACE), mem.u32(here + CHOICE)
    four = mem.u8(animation(mem, mem.u32(page + PAGE_HEAD), 1) + RUNS) != 0
    kind, second = written(at, four, game_at(mem, row, place) in GATE_ROWS)
    if (mem.u8(page + WRITTEN), mem.u8(page + SECOND_PAPER) != 0) != (kind, second):
        return None
    return Choice(row, place, at, 4 if four else 3, kind)


def kind_name(mem, chosen):
    """What a Choice is, in the game's words: "Rhythm Item", "Play Music"."""
    return game_text(mem, COFFEE, KIND_NAMES[chosen.kind])


def exhibit_name(mem, exhibit):
    """Its name, or the game's "???" while it hasn't been played (0024DF8C)."""
    number, row = exhibit.number, row_address(exhibit.row)
    if number in GATE_ROWS:
        shows = places.land_state(mem, mem.u32(row + ROW_WORLD), mem.u32(row + ROW_LAND)) >= GATE_OPEN
    else:
        shows = (medals.state(mem, number) or 0) >= PLAYED
    return title(mem, number) if shows else game_text(mem, COFFEE, "museum_question_name")


# The badges and the mascots: a grid of numbers, a byte per number in the file.
# in_hand: a byte that is on in the player's hands, and the one after it on
# once the menu is being left.
Grid = namedtuple("Grid", "kind size numbers states in_hand column row")
BADGES = Grid(V.BADGE_SCENE, V.BADGE_GRID, V.BADGE_NUMBERS, 0x2DCC, 0x100, 0x104, 0x108)
MASCOTS = Grid(V.MASCOT_SCENE, V.MASCOT_GRID, V.MASCOT_NUMBERS, 0x2DE0, 0xFC, 0x100, 0x104)
HIDDEN, HINT = 0, 1         # the states of a badge: "???", how to get it; from 2 on it is won


def in_hand(mem, here, flag):
    return bool(mem.u8(here + flag)) and not mem.u8(here + flag + 1)


def in_grid(mem, grid):
    """(number, state) the cursor is on in the badges or the mascots, None
    while the menu isn't in the player's hands."""
    here, played = scene.current(mem, grid.kind), medals.file(mem)
    if here is None or played is None or not in_hand(mem, here, grid.in_hand):
        return None
    number = mem.u8(grid.numbers + mem.u32(here + grid.row) * mem.u32(grid.size) + mem.u32(here + grid.column))
    return number, mem.u8(played + grid.states + number)


def badge(mem):
    """The label of the chosen badge's words, or None."""
    found = in_grid(mem, BADGES)
    if found is None:
        return None
    number, state = found
    if state == HIDDEN:
        return "badge_info_Hidden"
    return label_at(mem, (V.BADGE_HINTS if state == HINT else V.BADGE_NAMES) + 4 * number)


def mascot(mem):
    """The labels of the chosen mascot's name and description, or None."""
    found = in_grid(mem, MASCOTS)
    if found is None:
        return None
    number, state = found
    if state == HIDDEN:
        return "mascot_name_Hidden", "mascot_info_Hidden"
    return label_at(mem, V.MASCOT_NAMES + 4 * number), label_at(mem, V.MASCOT_ABOUTS + 4 * number)


MEMORY_IN_HAND, MEMORY_OPEN = 0xB4, 0xB6    # in the memories' scene; a byte per film


def memory(mem):
    """The labels of the chosen film's name and description, or None."""
    here = scene.current(mem, V.MEMORIES_SCENE)
    if here is None or not in_hand(mem, here, MEMORY_IN_HAND):
        return None
    at = mem.u32(here + cursor.MEMORY)
    if at >= cursor.MEMORIES:
        return None
    if not mem.u8(here + MEMORY_OPEN + at):
        return "movie_caption_NotOpen", "movie_info_NotOpen"
    return label_at(mem, V.MEMORY_NAMES + 4 * at), label_at(mem, V.MEMORY_ABOUTS + 4 * at)
