"""The menus that follow their own cursor (those on screens/menu.py), on a
small made-up memory. The names come from the game file."""

import os
import sys
import types
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from made_up import HAVE_GAME, HEAP, SAVE, SCENE, Memory  # noqa: E402

if HAVE_GAME:
    import system
    import strings
    from game import animations, cafe, challenge, cursor, goat, layers, medals, messages, museum, places, shop
    from game.language import game_text
    from verticalblank.context import Context
    from verticalblank.screen import Screen
    from verticalblank.step import step
    from screens.badges import Badges
    from screens.cafe import Cafe, CafeRest
    from screens.challenge_list import ChallengeList
    from screens.game_list import GameList
    from screens.goat import feeding_words
    from screens.mascots import Mascots
    from settings import DESCRIPTION, HIGH_SCORE, MENU, RATING, STAR
    from screens.memories import Memories
    from screens.menu import Rest
    from screens.museum import Museum
    from screens.shop import Shop, ShopRest
    from screens.tower import Tower
    V = system.VERSION

ROWS, LIST, PLACES, FIRST_ROW, FIRST_PLACE = (HEAP + 0x1000 * n for n in (6, 7, 8, 9, 10))


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class MenuTests(unittest.TestCase):
    def setUp(self):
        strings.LANGUAGE.now = lambda mem: "EN"
        self.addCleanup(lambda: strings.LANGUAGE.__dict__.pop("now"))
        self.said = []
        speech = types.SimpleNamespace(say=lambda text, interrupt=True: self.said.append((text, interrupt)))
        self.ctx = Context(speech, lambda text: None, None)
        self.ctx.strings, self.ctx.menu = strings.STRINGS, MENU

    def polls(self, screens, memory, count):
        """What is said in so many polls."""
        del self.said[:]
        mem = memory.now()
        for _ in range(count):
            step(screens, mem, self.ctx)
        self.assertEqual(self.ctx.errors, {})
        return list(self.said)

    def game_list(self, *rows):
        """The list with these rows: (kind, [numbers], state)."""
        memory = Memory(V.LIST_SCENE)
        memory.put((SCENE + cursor.ROWS, ROWS), (ROWS + cursor.ROW_LIST, LIST),
                   (ROWS + cursor.ROW_COUNT, len(rows)))
        memory.put((ROWS + places.STEP, 1), size=1)
        for n, (kind, numbers, state) in enumerate(rows):
            row, held = FIRST_ROW + 0x200 * n, PLACES + 0x40 * n
            memory.put((LIST + 4 * n, row), (row + cursor.PLACE_COUNT, len(numbers)),
                       (row + places.PLACES, held), (row + places.SAVED_ROW, n))
            memory.put((row + cursor.ROW_KIND, kind), (SAVE + places.LAND_STATES + n, state), size=1)
            if kind == cursor.WITH_ORDER:
                memory.put((row + cursor.ROW_ORDER, held + 0x20))
                memory.put(*((held + 0x20 + 4 * i, i) for i in range(len(numbers))))
            for i, number in enumerate(numbers):
                place = FIRST_PLACE + 0x1000 * n + 0x200 * i
                memory.put((held + 4 * i, place), (place + places.NUMBER, number))
                memory.put((place + places.KIND, kind), size=1)
        memory.put(*((SAVE + medals.SCORE + 2 * game, 0xFFFF) for game in range(medals.GAMES)), size=2)
        return memory

    def test_a_move_is_said_at_the_press(self):
        memory = self.game_list((0, [0x59, 0x05], 5), (0, [0x07], 5))
        memory.put((SAVE + medals.STATE + 0x59, 5), size=1)
        memory.put((SAVE + medals.SCORE + 2 * 0x59, 9523), size=2)      # as the save has it
        screens = [GameList()]
        (first, _), = self.polls(screens, memory, 3)
        self.assertTrue(first.startswith("Honeybee Land, Karate Man, Superb, 1 of 2, The key to karate"), first)
        self.assertTrue(first.endswith("High Score: 95"), first)
        memory.put((FIRST_ROW + cursor.PLACE_CHOSEN, 1))
        memory.put((ROWS + places.STEP, 5), size=1)
        (second, interrupts), = self.polls(screens, memory, 1)          # while the game still slides
        self.assertTrue(second.startswith("Fillbots, 2 of 2, This factory"), second)
        self.assertTrue(second.endswith("High Score: ---"), second)
        self.assertTrue(interrupts)
        memory.put((ROWS + cursor.ROW_CHOSEN, 1))
        memory.put((ROWS + places.STEP, 2), size=1)
        (third, _), = self.polls(screens, memory, 1)
        self.assertTrue(third.startswith("Machine Land, Air Rally, 1 of 1, "), third)
        self.assertEqual(self.polls(screens, memory, 5), [])            # once

    def test_the_skill_star_is_said_once_it_is_won(self):
        star = SAVE + medals.MARKS + medals.MARKS_SIZE * 0x59 + 2 * 7
        for mark, start in ((8999, "Honeybee Land, Karate Man, 1 of 1, "), (9000, "Honeybee Land, Karate Man, Skill Star, 1 of 1, ")):
            memory = self.game_list((0, [0x59], 5))
            memory.put((star, mark), size=2)
            (said, _), = self.polls([GameList()], memory, 3)
            self.assertTrue(said.startswith(start), said)

    def test_a_gate_a_tower_and_the_way_up(self):
        memory = self.game_list((2, [4, 5], 5), (1, [8, 0], 5))
        memory.put((SAVE + places.GATE_STATES + 5, 2), size=1)
        memory.put(*((SAVE + medals.TOWER_PROGRESS + n, 3) for n in range(places.TOWERS)), size=1)
        screens = [GameList()]
        self.assertEqual(self.polls(screens, memory, 3), [(
            "Honeybee Land, Saffron Trial, 1 of 2, Coin Toss, "
            "Toss the coin and catch it with the right timing., Easy, 1 Play: 15", True)])
        memory.put((FIRST_ROW + cursor.PLACE_CHOSEN, 1))
        self.assertEqual(self.polls(screens, memory, 1), [(
            "Saltwater Trial, 2 of 2, Coin Toss, "
            "Toss the coin and catch it with really good timing., Normal, Free", True)])
        memory.put((ROWS + cursor.ROW_CHOSEN, 1))
        self.assertEqual(self.polls(screens, memory, 1), [("Machine Land, Lush Tower, 1 of 2", True)])
        memory.put((ROWS + places.STEP, 8), size=1)
        self.assertEqual(self.polls(screens, memory, 1), [("To Heaven World, Up to Heaven World!", True)])
        memory.put((ROWS + places.STEP, 10), size=1)
        self.assertEqual(self.polls(screens, memory, 1), [("Machine Land, Lush Tower, 1 of 2", True)])
        memory.put((ROWS + places.STEP, 9), size=1)
        self.assertEqual(self.polls([GameList()], memory, 3), [("To Heaven World, Up to Heaven World!", True)])

    def test_only_the_land_until_its_talk_is_over(self):
        memory = self.game_list((0, [0x59], 3))
        screens = [GameList()]
        self.assertEqual(self.polls(screens, memory, 3), [("Honeybee Land", True)])
        opened = self.game_list((0, [0x59], 5))
        (said, _), = self.polls(screens, opened, 3)
        self.assertTrue(said.startswith("Honeybee Land, Karate Man, 1 of 1, The key"), said)
        gate = self.game_list((2, [4], 3))
        self.assertEqual(self.polls([GameList()], gate, 3), [("Honeybee Land", True)])

    def test_scores_and_descriptions_can_be_off(self):
        memory = self.game_list((0, [0x59, 0x05], 5))
        for option in (HIGH_SCORE, DESCRIPTION):
            self.addCleanup(setattr, option, "value", True)
            option.value = False
        self.assertEqual(self.polls([GameList()], memory, 3), [("Honeybee Land, Karate Man, 1 of 2", True)])

    def test_a_tower_that_cannot_be_entered_is_locked(self):
        memory = self.game_list((places.TOWER, [9, 6], 5))
        memory.put((SAVE + medals.TOWER_PROGRESS + 9, 3), size=1)
        screens = [GameList()]
        self.assertRegex(self.polls(screens, memory, 3)[0][0], "^[^,]+, Tibby's Mom, 1 of 2$")
        memory.put((FIRST_ROW + cursor.PLACE_CHOSEN, 1))
        self.assertEqual(self.polls(screens, memory, 1), [("Left-Hand Tower, locked, 2 of 2", True)])

    def test_nothing_while_an_event_plays_or_a_game_is_chosen(self):
        memory = self.game_list((0, [0x59], 5))
        for scene_state, step_now in ((1, 1), (0x101, 1), (0, 6), (0, 7)):
            memory.put((SCENE + 0x200, scene_state))
            memory.put((ROWS + places.STEP, step_now), size=1)
            self.assertEqual(self.polls([GameList()], memory, 5), [])

    def test_a_box_over_the_list_does_not_make_it_start_again(self):
        memory = self.game_list((0, [0x59], 5))

        class Box(Screen):
            overlay, shows = True, False

            def detect(self, mem):
                return self.shows

        box = Box()
        screens = [box, GameList()]
        self.assertEqual(len(self.polls(screens, memory, 3)), 1)
        box.shows = True
        self.polls(screens, memory, 3)
        box.shows = False
        self.assertEqual(self.polls(screens, memory, 5), [])

    def test_after_a_games_results_the_list_waits(self):
        memory = self.game_list((0, [0x59], 5))
        screens = [GameList()]
        memory.put((SCENE, V.SICK_BEATS_SCENE), (SCENE + 0x98, 0x4A))
        self.polls(screens, memory, 2)
        memory.put((SCENE, V.LIST_SCENE), (SCENE + 0x98, 0x47))
        (_, interrupts), = self.polls(screens, memory, 3)
        self.assertFalse(interrupts)

    def test_the_same_page_on_another_screen_is_not_said_again(self):
        mem = Memory(V.LIST_SCENE).now()
        for moved, news in ((True, ["Saved"]), (False, ["Café", "Saved"])):
            rest = Rest()
            rest.said = {(1, "T_to_shop"): "Café", (1, "T_save"): "Saving..."}
            rest.seen = {key: [words, 1] for key, words in rest.said.items()}
            if moved:
                rest.moved()
            rest.compare(mem, {})                               # hidden, by the slide if it is a move
            now = {(2, "T_to_shop"): "Café", (2, "T_save"): "Saved"}
            rest.compare(mem, now)
            self.assertEqual(rest.news(None, now)[1], news)

    def test_a_tower(self):
        # Lush Tower: two games with the same high score, said with each
        memory = Memory(V.TOWER_SCENE)
        memory.put(*((SCENE + medals.TOWER_GAMES + n, game)
                     for n, game in enumerate((0x0F, 0x25, 0x34, 0x4A, 0x5E))), size=1)
        for game in (0x0F, 0x25):
            memory.put((SAVE + medals.SCORE + 2 * game, 9301), size=2)
        screens = [Tower()]
        (first, _), = self.polls(screens, memory, 3)
        self.assertTrue(first.startswith("Spaceball, 1 of 5, "), first)
        self.assertIn("High Score: 93", first)
        memory.put((SCENE + medals.TOWER_AT, 1))
        (second, _), = self.polls(screens, memory, 1)
        self.assertTrue(second.startswith("Dog Ninja, 2 of 5, "), second)
        self.assertIn("High Score: 93", second)

    def test_the_cafe(self):
        shown = {"info_coinT_00": "522", "info_coinT_01": "×3", "info_coinT_02": "522", "info_goatT_00": "LV 1",
                 "info_goatT_01": "×19", "info_goatT_02": "×0", "info_goatT_03": "×1"}
        self.addCleanup(setattr, layers, "box_words", layers.box_words)
        layers.box_words = lambda mem, names: {name: shown[name] for name in names}
        memory = Memory(V.CAFE_SCENE)
        memory.put((SCENE + cafe.SINCE, 6), (SCENE + cursor.COUNTER, 3))
        memory.put((SCENE + cafe.STEP, cafe.CHOOSING), (SCENE + cafe.WHO, 25), (SAVE + cursor.LAST_IS_OPEN, 1),
                   *((SAVE + is_open, 1) for is_open in cafe.IS_OPEN.values()), size=1)
        screens = [Cafe()]
        self.assertEqual(self.polls(screens, memory, 3),
                         [("Shop, 5 of 7, you have 3 Flow Balls, 522 coins", True)])
        memory.put((SCENE + cursor.COUNTER, 1))
        self.assertEqual(self.polls(screens, memory, 1), [(
            "Feed Goat, 2 of 7, LV 1, you have 19 turnips, 0 silver turnips, 1 gold turnip, 522 coins", True)])
        memory.put((SCENE + cursor.HALF, 1))
        self.assertIn(", 3 of 7, LV 1, you have 19 turnips, ", self.polls(screens, memory, 1)[0][0])
        memory.put((SAVE + cafe.TURNIPS, 8), size=1)
        self.assertEqual(self.polls(screens, memory, 1), [("Pick Turnips", True)])
        memory.put((SCENE + cursor.COUNTER, 2))
        (barista, _), = self.polls(screens, memory, 1)
        self.assertTrue(barista.endswith(", 4 of 7"), barista)          # no numbers, and the old half ignored
        memory.put((SAVE + cafe.IS_OPEN[cafe.DARTS], 0), size=1)
        memory.put((SCENE + cursor.COUNTER, 0))
        self.assertEqual(self.polls(screens, memory, 1), [("locked, 1 of 7", True)])

    def test_the_first_visit_to_the_cafe_begins_with_a_talk(self):
        memory = Memory(V.CAFE_SCENE)
        memory.put((SCENE + cafe.SINCE, 6), (SCENE + cursor.COUNTER, 2), (SCENE + cafe.OPENING, 30))
        memory.put((SCENE + cafe.STEP, cafe.CHOOSING), (SCENE + cafe.WHO, 25), size=1)
        bar, many, one = SCENE + 0x1000, SCENE + 0x1100, SCENE + 0x1200
        screens = [Cafe()]
        self.assertTrue(cafe.entering(memory.now()))                             # so the button hints wait too
        self.assertEqual(self.polls(screens, memory, 3), [])
        memory.put((SCENE + cafe.BAR, bar), (bar + animations.LIST, many), (bar + animations.COUNT, 0x16),
                   (many + 4 * 0x12, one), (SCENE + cafe.OPENING, 0))
        memory.put((one + animations.ON, 1), size=1)                    # it turns to the barista
        self.assertTrue(cafe.entering(memory.now()))
        self.assertEqual(self.polls(screens, memory, 3), [])
        memory.put((one + animations.ON, 0), size=1)
        self.assertFalse(cafe.entering(memory.now()))
        self.assertTrue(self.polls(screens, memory, 3)[0][0].startswith("Talk to Barista, 4 of "))

    def test_the_cafes_numbers_are_said_again_only_when_they_change(self):
        rest, turnips = CafeRest(), (1, "info_goatT_01")
        rest.told = {"info_goatT_01": "19 turnips"}
        for shown, news in (("19 turnips", []), ("20 turnips", ["20 turnips"]), ("19 turnips", ["19 turnips"])):
            now = {turnips: shown}
            rest.compare(None, now)
            self.assertEqual(rest.news(None, now)[1], news)

    def test_the_shop(self):
        shelves, shelf = HEAP + 0x6000, HEAP + 0x7000
        memory = Memory(V.SHOP_SCENE)
        memory.put((SCENE + shop.CATEGORY, shop.GAMES), (SCENE + shop.SHELVES + 4 * shop.GAMES, shelves),
                   (SCENE + shop.SHELVES, shelves), (shelves + shop.ON_SHELF, shelf), (shelf + shop.COUNT, 3))
        memory.put((SCENE + shop.STEP, shop.CHOOSING), size=1)
        states = SAVE + shop.CATEGORIES[shop.GAMES].states
        memory.put((states, 2), (states + 3, 2), size=1)
        screens = [Shop()]
        (first, _), = self.polls(screens, memory, 3)
        self.assertIn(", 3 of 3, ", first)
        memory.put((SCENE + shop.STEP, 0xB), size=1)
        (first, _), = self.polls(screens, memory, 1)
        self.assertRegex(first, r"^shelf 1 of 6, Bouncy Road, 5 Flow Balls, 1 of 3, ")
        for place in (1, 2):                                            # each "locked" by itself
            memory.put((shelves + shop.PLACE, place))
            (secret, _), = self.polls(screens, memory, 1)
            self.assertRegex(secret, r"^locked, %d of 3, [^,]*$" % (place + 1))
        memory.put((shelves + shop.PLACE, 0), (shelves + shop.PAGE, 1))
        (second, _), = self.polls(screens, memory, 1)
        self.assertRegex(second, r"^shelf 2 of 6, [^,]+, \d+ Flow Balls?, 1 of 3, ")
        memory.put((states + 3, 4), size=1)                             # bought
        (sold, _), = self.polls(screens, memory, 1)
        self.assertRegex(sold, r"^Sold out., 1 of 3, ")
        self.assertNotIn("shelf", sold)
        memory.put((states + 3, 9), size=1)                             # a state we don't know
        self.assertEqual(self.polls(screens, memory, 1), [])

    def test_the_money_in_the_shop(self):
        now = {(1, "noriT"): "×3", (1, "moneyT"): "1", (1, "goatT"): "Hi"}
        self.addCleanup(setattr, shop, "at", shop.at)
        choosing, shelf = shop.Goods(0, None, None, None, None, None), shop.Goods(0, 1, 0, 3, 7, shop.SOLD)
        rest, money = ShopRest(), ["you have 3 Flow Balls", "you have 1 coin", "Hi"]
        for goods, said in ((choosing, list(now.values())), (shelf, money), (None, money)):     # None: buying
            shop.at = lambda mem, goods=goods: goods
            self.assertEqual(list(rest.dress(None, now, None).values()), said)

    def test_the_museum(self):
        memory = Memory(V.MUSEUM_SCENE)
        memory.put((SCENE + museum.STEP, museum.CHOOSING), size=1)
        mem = memory.now()
        for place in range(2):
            memory.put((SAVE + medals.STATE + museum.game_at(mem, 0, place), 2), size=1)
        screens = [Museum()]
        (first, _), = self.polls(screens, memory, 3)
        self.assertRegex(first, r"^Honeybee Land, [^,?]+, 1 of 4$")
        memory.put((SCENE + museum.PLACE, 1))
        self.assertRegex(self.polls(screens, memory, 1)[0][0], r"^[^,?]+, 2 of 4$")
        game = museum.game_at(mem, 0, 0)
        memory.put((SAVE + medals.STATE + game, 5), size=1)
        memory.put((SAVE + medals.MARKS + medals.MARKS_SIZE * game + 2 * 7, 10000), size=2)
        memory.put((SCENE + museum.PLACE, 0))
        self.assertRegex(self.polls(screens, memory, 1)[0][0], r"^[^,?]+, Superb, Skill Star, 1 of 4$")
        memory.put((SCENE + museum.PLACE, 2))
        self.assertEqual(self.polls(screens, memory, 1), [("locked, 3 of 4", True)])
        for option, line in ((RATING, r"^[^,?]+, Skill Star, 1 of 4$"), (STAR, r"^[^,?]+, 1 of 4$")):
            self.addCleanup(setattr, option, "value", True)
            option.value = False
            memory.put((SCENE + museum.PLACE, 1))
            self.polls(screens, memory, 1)
            memory.put((SCENE + museum.PLACE, 0))
            self.assertRegex(self.polls(screens, memory, 1)[0][0], line)
        memory.put((SCENE + museum.PLACE, 2))
        self.polls(screens, memory, 1)
        memory.put((SCENE + museum.ROW, 2))
        self.assertRegex(self.polls(screens, memory, 1)[0][0], r"^[^?]+, locked, 1 of 1$")     # a closed gate

    def test_the_page_of_a_game_in_the_museum(self):
        memory = Memory(V.MUSEUM_SCENE)
        memory.put((SCENE + museum.STEP, museum.CHOOSING), size=1)
        for name in ("choice", "is_opened", "card"):
            self.addCleanup(setattr, museum, name, getattr(museum, name))
        now = {"at": None, "open": False, "card": None}
        museum.choice = lambda mem: now["at"]
        museum.is_opened = lambda mem: now["open"]
        museum.card = lambda mem: now["card"]
        page_screen, shown = Museum(), {}
        page_screen.shown = lambda mem: shown
        self.polls([page_screen], memory, 3)
        memory.put((SCENE + museum.STEP, museum.ON_PAGE), size=1)
        shown.update(titleT_game1="???", titleT="Karate Man", numberT="86", scoreT="Score", starT="Skill Star")
        page = [museum.Choice(0, 0, at, 4, at) for at in range(4)]
        now["at"] = page[0]
        self.assertEqual(self.polls([page_screen], memory, 2), [("High Score: 86, Skill Star, Rhythm Item, locked, 1 of 4", True)])
        now["at"] = page[1]
        self.assertEqual(self.polls([page_screen], memory, 2), [("Play Music, locked, 2 of 4", True)])
        now.update(at=None, open=True)
        self.assertEqual(self.polls([page_screen], memory, 2), [])
        now.update(at=page[1], open=False)
        self.assertEqual(self.polls([page_screen], memory, 2), [("Play Music, locked, 2 of 4", True)])     # closed again
        self.addCleanup(setattr, layers, "box_words", layers.box_words)
        layers.box_words = lambda mem, names: {name: "caption of " + name for name in names}
        now.update(at=None, open=True, card=museum.Card(0, 0, 1, 3))
        self.assertEqual(self.polls([page_screen], memory, 2), [("OK, caption of message_okT, 2 of 3", True)])
        now["card"] = museum.Card(0, 0, 2, 3)
        self.assertEqual(self.polls([page_screen], memory, 2), [("Superb, caption of message_hiT, 3 of 3", True)])
        now.update(at=page[2], open=False, card=None)
        shown.update(titleT_game1="View Epilogue")
        self.assertEqual(self.polls([page_screen], memory, 2), [("View Epilogue, 3 of 4", True)])
        shown.update(titleT_game1="Play Game", commonT="Hit the pots!")
        now["at"] = page[3]
        self.assertEqual(self.polls([page_screen], memory, 2), [("Play Game, 4 of 4, Hit the pots!", True)])
        now["at"] = None
        memory.put((SCENE + museum.STEP, museum.CHOOSING), size=1)
        self.assertRegex(self.polls([page_screen], memory, 2)[0][0], r"^[^,]+, 1 of 4$")     # without the land

    def test_feeding_the_goat(self):
        def say(at, last):
            return feeding_words(at, last, lambda name, number: "%d %s" % (number, name), lambda: "LV %d" % at.level)
        first = goat.Feeding(0, 19, None, 1, 0)
        launched, eaten = first._replace(left=18), first._replace(left=18, full=20)
        coins = eaten._replace(chosen=goat.COINS, left=522, loaded=1)
        self.assertEqual(say(first, None), ["19 turnips", "LV 1", "0%"])
        self.assertEqual(say(launched, first), ["18 turnips"])
        self.assertEqual(say(eaten, launched), ["20%"])
        self.assertEqual(say(coins, eaten), ["522 coins", "1 silver_turnips"])
        self.assertEqual(say(eaten._replace(level=2, full=5), eaten), ["LV 2", "5%"])
        self.assertEqual(say(eaten._replace(level=2, full=20), eaten), ["LV 2", "20%"])
        self.assertEqual(say(launched._replace(full=None), None), ["18 turnips", "LV 1"])   # the highest level

    def test_the_choices_of_a_page(self):
        kinds = [museum.written(at, four=False, gate=False) for at in range(3)]
        self.assertEqual(kinds, [(museum.PAPER, False), (museum.MUSIC, False), (museum.PLAY, False)])
        kinds = [museum.written(at, four=True, gate=True) for at in range(4)]
        self.assertEqual(kinds, [(museum.PAPER, False), (museum.PAPER, True), (museum.MUSIC, False),
                                 (museum.PLAY, False)])

    def wheel(self):
        """Challenge Land's wheel: in Saffron World 0, 4 (super hard) and a
        closed one, in Saltwater World 10. Returns the memory and the wheel."""
        memory, lists, wheel = Memory(V.CHALLENGE_SCENE), HEAP + 0xB000, HEAP + 0x16000
        memory.put((V.CHALLENGE_LISTS, lists), (SCENE + cursor.WHEEL, wheel))
        for world, numbers in enumerate(((0, 4, 1), (10,))):
            memory.put((lists + cursor.WORLD_COUNTS + 4 * world, len(numbers)))
            memory.put(*((lists + cursor.WORLD_LISTS + cursor.WORLD_SIZE * world + n, number)
                         for n, number in enumerate(numbers)), size=1)
        for number in (0, 4, 10):
            at = lists + challenge.CHALLENGE_SIZE * number
            memory.put((at + challenge.IS_HARD, number == 4), (wheel + cursor.WHEEL_OPEN + number, 1), size=1)
            for where, label in ((challenge.NAME, "name"), (challenge.ABOUT, "explain")):
                memory.put(*((at + where + n, letter) for n, letter in enumerate(
                    b"treasure_world_%s_%02d" % (label.encode(), number))), size=1)
        memory.put((SCENE + cursor.LAND_STEP, challenge.WHEEL_CHOOSING), size=1)
        return memory, wheel

    def test_the_wheel_of_challenges(self):
        memory, wheel = self.wheel()
        step_at, screens = SCENE + cursor.LAND_STEP, [ChallengeList()]
        memory.put((step_at, challenge.WHEEL_COMING), size=1)
        self.assertEqual(self.polls(screens, memory, 3), [])            # coming in
        memory.put((step_at, challenge.WHEEL_CHOOSING), size=1)
        self.assertEqual(self.polls(screens, memory, 3), [
            ("Saffron World, Simplicity Is Best, 1 of 2, Let's start out simple, shall we?", True)])
        memory.put((wheel + cursor.WHEEL_PLACES, 1))
        (hard, _), = self.polls(screens, memory, 1)                     # at the press
        self.assertRegex(hard, r"^[^,]+, Super Hard!, 2 of 2, ")
        memory.put((wheel + cursor.WHEEL_WORLD, 1), size=1)
        (world, _), = self.polls(screens, memory, 1)
        self.assertRegex(world, r"^Saltwater World, .+, 1 of 1, ")
        memory.put((step_at, 0x25), size=1)                             # asked to pay, then No
        self.assertEqual(self.polls(screens, memory, 3), [])
        memory.put((step_at, challenge.WHEEL_CHOOSING), size=1)
        self.assertEqual(self.polls(screens, memory, 3), [])
        memory.put((step_at, challenge.SIGN), size=1)
        self.polls(screens, memory, 3)
        memory.put((step_at, challenge.WHEEL_CHOOSING), size=1)         # the wheel anew
        self.assertRegex(self.polls(screens, memory, 3)[0][0], r"^Saltwater World, ")
        memory.put((step_at, 3), size=1)
        self.assertFalse(screens[0].detect(memory.now()))               # the entrance is another file's

    def test_a_cleared_challenge(self):
        memory, wheel = self.wheel()
        memory.put((SAVE + challenge.CLEARED + 4, 1), size=1)
        screens = [ChallengeList()]
        (first, _), = self.polls(screens, memory, 3)
        self.assertNotIn("Clear", first)                                # only the other one is
        memory.put((wheel + cursor.WHEEL_PLACES, 1))
        (cleared, _), = self.polls(screens, memory, 1)
        self.assertRegex(cleared, r"^[^,]+, Clear, Super Hard!, 2 of 2, ")

    def test_the_wheels_other_words_and_the_sign(self):
        memory, _wheel = self.wheel()
        shown = {(1, "T_c_stage_01"): "Aim True", (1, "T_Hard_07"): "Super Hard!", (1, "c_nameT"): "Saffron World",
                 (2, "explainT"): "Let's start out simple, shall we?", (2, "money_T"): "Challenge Charge: 5 coins"}
        screen = ChallengeList()
        screen.rest.texts = types.SimpleNamespace(read=lambda mem: dict(shown))
        said = self.polls([screen], memory, 4)
        self.assertEqual([words for words, _ in said[1:]], ["Challenge Charge: 5 coins"])
        self.assertFalse(said[1][1])                                    # waits for the name
        shown.clear()
        shown.update({(3, "T_signboard"): "Simplicity Is Best", (3, "money_T"): "Challenge Charge: 5 coins",
                      (3, "T_ok1P"): "OK?"})
        memory.put((SCENE + cursor.LAND_STEP, challenge.SIGN), size=1)
        self.assertEqual(self.polls([screen], memory, 4), [("OK?", False)])

    def test_every_challenge_has_words_in_every_language(self):
        for language in messages.FOLDERS.values():
            strings.LANGUAGE.now = lambda mem, language=language: language
            mem = Memory(V.CHALLENGE_SCENE).now()
            for world in range(cursor.WORLDS):
                self.assertTrue(challenge.world_name(mem, world), (language, world))
            for number in range(40):
                for label in ("name", "explain"):
                    self.assertTrue(game_text(mem, challenge.TREASURE, "treasure_world_%s_%02d" % (label, number)),
                                    (language, number, label))
            for label in ("select_world_T_Hard", "tutorial_clear_clearT"):
                self.assertTrue(game_text(mem, places.LAYOUT, label), (language, label))

    def test_badges_mascots_and_memories(self):
        for screen, kind, sizes, in_hand, place, states in (
                (Badges, V.BADGE_SCENE, V.BADGE_GRID, 0x100, 0x104, 0x2DCC),
                (Mascots, V.MASCOT_SCENE, V.MASCOT_GRID, 0xFC, 0x100, 0x2DE0)):
            memory, screens = Memory(kind), [screen()]
            memory.put((sizes, 5), (sizes + 4, 4))
            self.assertEqual(self.polls(screens, memory, 3), [])        # not in the player's hands
            memory.put((SCENE + in_hand, 1), size=1)
            self.assertRegex(self.polls(screens, memory, 3)[0][0], r"^locked, 1 of 20")
            memory.put((SCENE + place, 1))
            self.assertRegex(self.polls(screens, memory, 1)[0][0], r"^locked, 2 of 20")
            memory.put((SAVE + states + 1, 2), size=1)
            self.assertRegex(self.polls(screens, memory, 1)[0][0], r"^[^?]+, 2 of 20")
        memory, screens = Memory(V.MEMORIES_SCENE), [Memories()]
        memory.put((SCENE + 0xB4, 1), (SCENE + 0xB6, 1), size=1)
        self.assertEqual(self.polls(screens, memory, 3),
                         [("Farewell, 1 of 3, Here's hoping we see each other again!", True)])
        memory.put((SCENE + cursor.MEMORY, 1))
        self.assertEqual(self.polls(screens, memory, 1), [("locked, 2 of 3, Coming soon! Or eventually!", True)])

    def test_the_other_menus_have_words_in_every_language(self):
        memory = Memory(V.CAFE_SCENE)
        mem, played = memory.now(), SAVE
        labels = {("coffee.msbt", cafe.caption(mem, SCENE, played, *at))
                  for at in ((0, 0), (1, 0), (1, 1), (2, 0), (3, 0), (4, 0), (4, 1))}
        memory.put(*((SAVE + is_open, 1) for is_open in cafe.IS_OPEN.values()), (SCENE + cafe.WHO, 25),
                   (SAVE + cafe.TURNIPS, 1), size=1)
        mem = memory.now()
        labels |= {("coffee.msbt", cafe.caption(mem, SCENE, played, *at)) for at in ((0, 0), (1, 0), (1, 1), (2, 0), (3, 0))}
        labels |= {("coffee.msbt", "museum_question_name")}
        for table, count, part in ((V.BADGE_NAMES, 20, "game_info.msbt"), (V.BADGE_HINTS, 20, "game_info.msbt"),
                                   (V.MASCOT_NAMES, 20, "game_info.msbt"), (V.MASCOT_ABOUTS, 20, "game_info.msbt"),
                                   (V.MEMORY_NAMES, 3, "coffee.msbt"), (V.MEMORY_ABOUTS, 3, "coffee.msbt")):
            labels |= {(part, places.label_at(mem, table + 4 * n)) for n in range(count)}
        labels |= {("game_info.msbt", label) for label in ("badge_info_Hidden", "mascot_name_Hidden",
                                                           "mascot_info_Hidden")}
        labels |= {("coffee.msbt", label) for label in ("movie_caption_NotOpen", "movie_info_NotOpen")}
        rows = [(row, mem.u32(museum.row_address(row))) for row in range(museum.ROWS)]
        for language in messages.FOLDERS.values():
            strings.LANGUAGE.now = lambda mem, language=language: language
            for part, label in labels:
                self.assertTrue(game_text(mem, part, label), (language, label))
            for row, count in rows:
                self.assertTrue(museum.row_name(mem, row), (language, row))
                for place in range(count):
                    number = museum.game_at(mem, row, place)
                    self.assertTrue(museum.title(mem, number), (language, row, place, number))
                    for category in (shop.ITEMS, shop.MUSIC):
                        found = shop.words(mem, shop.Goods(category, row, place, count, number, shop.FOR_SALE))
                        self.assertTrue(all(found), (language, category, number, found))
            for thing in range(shop.GAME_COUNT):
                found = shop.words(mem, shop.Goods(shop.GAMES, 0, 0, 3, thing, shop.FOR_SALE))
                self.assertTrue(all(found), (language, thing, found))
            for state in (shop.SECRET, shop.SOLD):
                name, price, about = shop.words(mem, shop.Goods(shop.GAMES, 0, 0, 3, 0, state))
                self.assertTrue(name and about and price is None, (language, state))
            for category in range(3):
                name, _, about = shop.words(mem, shop.Goods(category, None, None, None, None, None))
                self.assertTrue(name and about, (language, category))

    def test_every_place_has_words_in_every_language(self):
        mem = Memory(V.LIST_SCENE).now()
        for language in messages.FOLDERS.values():
            strings.LANGUAGE.now = lambda mem, language=language: language
            for kind, numbers in ((places.GAME, [n for n in range(medals.GAMES)]),
                                  (places.GATE, [n for n in range(places.GATES) if n % 4 != 3]),
                                  (places.TOWER, range(places.TOWERS)), (places.WAY, (0, 1))):
                for number in numbers:
                    found = places.words(mem, places.Place(kind, number, (0, 0), True))
                    self.assertTrue(found and all(found.values()), (language, kind, number, found))
            for land in [(0, row) for row in range(10)] + [(1, row) for row in range(5)]:
                self.assertTrue(places.land_name(mem, land), (language, land))


if __name__ == "__main__":
    unittest.main()
