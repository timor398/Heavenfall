"""The general reader on real memory copies (recordings, not in git), and the
game's text codes. The copies are skipped if they aren't there."""

import os
import pickle
import sys
import types
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
STATES = os.path.join(paths.RECORDINGS, "2026-11-24 states")
if HAVE_GAME:
    import system
    import words
    from game import panes, scene
    from retroaccess import systems
    from retroaccess.context import Context
    from retroaccess.memory import LiveMemory
    from retroaccess.options import Menu
    from retroaccess.retroarch import RetroArchError
    from retroaccess.step import step
    from screens.everything import Everything

LINEAR, HEAP = 0x30000000, 0x8000000
LIST_SCENE = 0x892AB00      # in the game list copy


def copy(name, changes=()):
    with open(os.path.join(STATES, name), "rb") as f:
        saved = {k: bytearray(v) for k, v in pickle.load(f).items()}
    for addr, value in changes:
        part, start = ("lin", LINEAR) if addr >= LINEAR else ("heap", HEAP)
        saved[part][addr - start] = value
    regions = system.SYSTEM.regions
    pieces = [(regions["data"][0], bytes(saved["data"])),
              (regions["heap"][0], bytes(saved["heap"])), (LINEAR, bytes(saved["lin"]))]
    return LiveMemory(systems.RomFile(pieces + system.SYSTEM.rom().pieces).read)


@unittest.skipUnless(HAVE_GAME and os.path.isdir(STATES), "needs the game and the recordings")
class CopyTests(unittest.TestCase):
    def said(self, mem, polls=20):
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        for _ in range(polls):
            step(self.screens, mem, ctx)
        self.assertEqual(ctx.errors, {})
        return said

    def setUp(self):
        self.screens = [Everything()]

    def test_game_select(self):
        said = self.said(copy("game select karate man.pickle"))
        self.assertEqual(len(said), 1)      # everything once, together
        for words in ("Fillbots", "Honeybee Land", "High Score: ---"):
            self.assertIn(words, said[0])
        self.assertNotIn("Café", said[0])   # loaded but hidden

    def test_game_list_waits_until_it_is_in_hand(self):
        name = "game select karate man.pickle"
        for busy in (1, 0x101):     # coming in, an event playing
            self.assertEqual(self.said(copy(name, [(LIST_SCENE + 0x200, busy & 0xFF),
                                                   (LIST_SCENE + 0x201, busy >> 8)])), [])
        said = self.said(copy(name))        # ready: the name first
        self.assertTrue(said[0].startswith("Fillbots, This factory"), said)

    def test_coin_key(self):
        from keys import say_coins
        for name, want in (("game select karate man.pickle", ["6 coins"]),
                           ("list start.pickle", [])):     # not shown there
            said = []
            ctx = types.SimpleNamespace(say=said.append, log=lambda text: None)
            say_coins(copy(name), ctx)
            self.assertEqual(said, want)

    def test_title_without_the_waiting_pause_menu(self):
        # the list copy, with the title switched on and the file menu off
        mem = copy("list start.pickle", [(0x3119A238, 1), (0x3119A2B8, 0)])
        said = self.said(mem)
        self.assertEqual(len(said), 1)
        self.assertTrue(said[0].startswith("Press A!"))
        self.assertNotIn("Pause", said[0])
        self.assertNotIn("Select save data", said[0])


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class SpeakableTests(unittest.TestCase):
    def test_a_colour_code_does_not_end_the_text(self):
        # "The <colour>Cafe<colour> is open" as in the message file
        units = [ord(c) for c in "The "] + [0x0E, 0, 3, 4, 0xE4, 0xFF00]
        units += [ord(c) for c in "Cafe "] + [0x0E, 0, 3, 4, 0, 0xFF00]
        units += [ord(c) for c in "is open"] + [0, 0x41]
        self.assertEqual(panes.text_end(units), len(units) - 2)
        self.assertEqual(panes.speakable(units[:-2]), "The Cafe is open")

    def test_codes_glyphs_and_lines(self):
        units = [ord(c) for c in "Hold"] + [0x0E, 0, 3, 4, 0x4924, 0xFFB3, 0x20, 0xE000]
        units += [0x0A] + [ord(c) for c in "now"] + [0x0F, 1, 2, ord("!")]
        self.assertEqual(panes.speakable(units), "Hold A now!")


@unittest.skipUnless(HAVE_GAME and os.path.isdir(STATES), "needs the game and the recordings")
class LanguageTests(unittest.TestCase):
    def test_every_language_is_told_from_its_text(self):
        texts = words.LANGUAGE.__class__
        from game import language
        found = language.texts()
        self.assertEqual(sorted(found), ["EN", "FR", "GE", "IT", "SP"])
        start, size = system.SYSTEM.regions["heap"]
        for code, data in found.items():
            heap = bytearray(size)
            heap[0x1000:0x1000 + len(data)] = data
            mem = LiveMemory(systems.RomFile([(start, bytes(heap))]).read)
            self.assertEqual(texts().now(mem), code)
            self.assertIn("{}", words.WORDS["coins_" + code])

    def test_the_recorded_game_is_english(self):
        self.assertEqual(words.LANGUAGE.__class__().now(copy("list start.pickle")), "EN")


class FakeTexts:
    def __init__(self, texts):
        self.texts = texts

    def read(self, mem):
        return self.texts


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class SayingTests(unittest.TestCase):
    """What is said for a row of situations: (words, cuts off?)."""

    def setUp(self):
        words.LANGUAGE.now = lambda mem: "EN"
        self.addCleanup(lambda: words.LANGUAGE.__dict__.pop("now"))
        ready = scene.ready
        scene.ready = lambda mem: True
        self.addCleanup(lambda: setattr(scene, "ready", ready))
        for name in ("is_menu", "names_slide", "is_results"):
            self.addCleanup(setattr, scene, name, getattr(scene, name))
            setattr(scene, name, lambda mem: False)
        from game import talk
        box_name = talk.box_name
        talk.box_name = lambda mem: None
        self.addCleanup(lambda: setattr(talk, "box_name", box_name))
        from game import medals
        coming = medals.tower_ending_coming
        medals.tower_ending_coming = lambda mem: False
        self.addCleanup(lambda: setattr(medals, "tower_ending_coming", coming))
        from game import challenge, cursor, rhythm
        self.addCleanup(setattr, challenge, "page_is_old", challenge.page_is_old)
        challenge.page_is_old = lambda mem: False
        self.addCleanup(setattr, cursor, "position", cursor.position)
        cursor.position = lambda mem: None
        self.addCleanup(setattr, rhythm, "playing", rhythm.playing)
        rhythm.playing = lambda mem: False
        from screens import everything
        self.addCleanup(setattr, everything.SAY_BUBBLES, "value", everything.SAY_BUBBLES.value)
        pictures = everything.PICTURES
        everything.PICTURES = {}
        self.addCleanup(lambda: setattr(everything, "PICTURES", pictures))

    def play(self, *situations):
        said = []
        speech = types.SimpleNamespace(
            say=lambda words, interrupt=True: said.append((words, interrupt)))
        ctx = Context(speech, lambda text: None, None)
        reader = Everything()
        for texts in situations:
            reader.texts = FakeTexts(texts)
            for _ in range(8):
                step([reader], None, ctx)
        self.assertEqual(ctx.errors, {})
        return said

    def test_while_an_event_plays_only_talk_is_said(self):
        scene.ready = lambda mem: False
        talk = {(1, "T_name"): "Donna", (1, "T_window"): "Whoa!"}
        list_texts = {(2, "explainT_game"): "Chameleons...", (2, "stageT"): "Donut Land"}
        self.assertEqual(self.play(list_texts, {**list_texts, **talk}, list_texts),
                         [("Donna, Whoa!", True)])

    def test_a_talk_in_a_box_of_its_own_is_said_during_an_event(self):
        # the Perfect Campaign notice: the game's talk types into campaignT
        # while the tower counts as an event playing
        from game import talk
        scene.ready = lambda mem: False
        talk.box_name = lambda mem: "campaignT"
        tower = {(2, "titleT"): "Barbershop Remix", (2, "stageT"): "Barbershop Tower"}
        notice = {(3, "campaignT"): "Right now, Challenge Land is hosting the Perfect Campaign, Rhythm Tweezers!"}
        self.assertEqual(self.play({**tower, **notice}),
                         [("Right now, Challenge Land is hosting the Perfect Campaign, Rhythm Tweezers!", True)])

    def test_nothing_while_a_towers_ending_is_coming(self):
        # the remix's page shows for a second before the tower's ending talk
        from game import medals
        medals.tower_ending_coming = lambda mem: True
        page = {(2, "titleT"): "Barbershop Remix", (2, "record_scoreT"): "High Score: 94"}
        self.assertEqual(self.play(page), [])

    def test_bubbles_in_the_real_game_are_a_setting(self):
        from game import rhythm
        from screens.everything import SAY_BUBBLES
        bubble, banner = (1, "window_T"), (1, "TextBox_00")
        shown = {bubble: "Yay!", banner: "Go for Perfect!"}
        for on, playing, said in ((True, True, "Yay!, Go for Perfect!"),
                                  (False, True, "Go for Perfect!"),     # not the game's own bubble
                                  (False, False, "Yay!, Go for Perfect!")):     # the practice
            SAY_BUBBLES.value = on
            rhythm.playing = lambda mem, playing=playing: playing
            self.assertEqual(self.play(shown), [(said, True)])

    def test_a_place_come_back_to_quickly_is_said_again(self):
        # Challenge Land: from the entrance to the campaign and back within a second
        entrance, campaign = {(1, "titleT_game2"): "Entrance"}, {(1, "titleT_game1"): "Campaign"}
        self.assertEqual(self.play(entrance, campaign, entrance, campaign),
                         [("Entrance", True), ("Campaign", True), ("Entrance", True), ("Campaign", True)])
        self.assertEqual(self.play(entrance, {}, entrance), [("Entrance", True)])       # a blink

    def test_practice_lines_the_game_says_itself_follow_the_setting(self):
        from screens.everything import SAY_BUBBLES
        count = {(1, "window_T"): "One flipper-roll!"}
        for on, said in ((True, [("One flipper-roll!", True)]), (False, [])):
            SAY_BUBBLES.value = on
            self.assertEqual(self.play(count), said)
        self.assertEqual(self.play({(1, "window_T"): "Very nice."}), [("Very nice.", True)])

    def test_the_challenge_trains_page_waits_for_the_next_game(self):
        # after "Clear!" the page is still the one of the game just played
        from game import challenge
        page = {(1, "titleT_game1"): "Karate Man", (2, "ruleT"): "Score Goal"}
        reader, said = Everything(), []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        for old, texts in ((True, page), (True, {**page, (1, "goalT"): "Goal!"}),
                           (False, {**page, (1, "titleT_game1"): "Spaceball"})):
            challenge.page_is_old = lambda mem, old=old: old
            reader.texts = FakeTexts(texts)
            for _ in range(8):
                step([reader], None, ctx)
        self.assertEqual(ctx.errors, {})
        self.assertEqual(said, ["Goal!", "Spaceball, Score Goal"])

    def test_a_number_drawn_as_a_picture_follows_its_word(self):
        from screens import everything
        shown = {"score": None}
        everything.PICTURES = {"score": (lambda mem: shown["score"], None)}
        said = []
        speech = types.SimpleNamespace(
            say=lambda words, interrupt=True: said.append((words, interrupt)))
        ctx = Context(speech, lambda text: None, None)
        reader = Everything()
        reader.texts = FakeTexts({(1, "T_hiscore"): "High Score"})
        for score in (None, "93"):
            shown["score"] = score
            for _ in range(8):
                step([reader], None, ctx)
        self.assertEqual(said, [("High Score", True), ("93", False)])

    def test_a_picture_follows_its_box_each_time(self):
        # a game's result after its name on the game list, also when the next
        # game has the same result
        from screens import everything
        everything.PICTURES = {"rating": (lambda mem: "Superb", "titleT_game1")}
        said = []
        speech = types.SimpleNamespace(
            say=lambda words, interrupt=True: said.append((words, interrupt)))
        ctx = Context(speech, lambda text: None, None)
        reader = Everything()
        for name in ("Karate Man", "Fillbots"):
            reader.texts = FakeTexts({(1, "titleT_game1"): name, (1, "explainT_game"): name + "!"})
            for _ in range(8):
                step([reader], None, ctx)
        self.assertEqual(said, [("Karate Man, Superb, Karate Man!", True),
                                ("Fillbots, Superb, Fillbots!", True)])

    def test_the_place_in_a_menu_comes_after_the_name(self):
        # also when the next name has the same place (another row of the game
        # list), with the names hidden in between while they slide
        from game import cursor
        from screens import everything
        everything.PICTURES = {"rating": (lambda mem: "Superb", "titleT_game1")}
        name, about = (1, "titleT_game1"), (1, "explainT_game")
        for on, said_wanted in (
                (True, ["Karate Man, Superb, 1 of 4, Punch!", "Fillbots, Superb, 1 of 4, Fill!",
                        "Rhythm Rally, Superb, 2 of 4, Hit!"]),
                (False, ["Karate Man, Superb, Punch!", "Fillbots, Superb, Fill!", "Rhythm Rally, Superb, Hit!"])):
            reader, said = Everything(), []
            speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
            ctx = Context(speech, lambda text: None, None)
            ctx.words, ctx.menu = words.WORDS, Menu([])
            ctx.menu.positions.value = on
            for at, texts in (((1, 4), {name: "Karate Man", about: "Punch!"}), ((1, 4), {}),
                              ((1, 4), {name: "Fillbots", about: "Fill!"}),
                              ((2, 4), {name: "Rhythm Rally", about: "Hit!"})):
                cursor.position = lambda mem, at=at: at
                reader.texts = FakeTexts(texts)
                for _ in range(8):
                    step([reader], None, ctx)
            self.assertEqual(ctx.errors, {})
            self.assertEqual(said, said_wanted)

    def test_a_games_high_score_comes_again_with_its_name(self):
        # two games in a tower with the same high score: said with each
        t, h = (1, "titleT"), (2, "record_scoreT")     # on two screens, as in a tower
        self.assertEqual(self.play({t: "Spaceball", h: "High Score: 93"},
                                   {t: "Dog Ninja", h: "High Score: 93"}),
                         [("Spaceball, High Score: 93", True), ("Dog Ninja, High Score: 93", True)])

    def test_the_shops_coins_come_again_after_a_quick_look_beside_it(self):
        # the name is hidden while the places slide
        n, c = (1, "titleT_game1"), (1, "info_coinT_02")
        shop, museum = {n: "Shop", c: "372"}, {n: "To Museum"}
        self.assertEqual(self.play(shop, {c: "372"}, museum, {}, shop),
                         [("Shop, 372", True), ("To Museum", True), ("Shop, 372", True)])

    def test_a_price_is_not_said_while_its_name_slides(self):
        scene.names_slide = lambda mem: True
        n, c = (1, "titleT_game1"), (1, "info_coinT_02")
        self.assertEqual(self.play({n: "To Museum"}, {c: "372"}, {n: "To Museum"}, {n: "Shop", c: "372"}),
                         [("To Museum", True), ("Shop, 372", True)])

    def polls_until_said(self, texts):
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        reader = Everything()
        reader.texts = FakeTexts(texts)
        polls = 0
        while not said and polls < 20:
            step([reader], None, ctx)
            polls += 1
        return polls

    def test_the_cafe_says_what_its_numbers_are(self):
        from screens.cafe import Cafe
        name = (1, "titleT_game1")
        shop = {name: "Shop", (1, "info_coinT_01"): "×3", (1, "info_coinT_02"): "522"}
        goat = {name: "Feed Goat", (1, "info_goatT_00"): "LV 1", (1, "info_goatT_01"): "×19",
                (1, "info_goatT_02"): "×0", (1, "info_goatT_03"): "×1", (1, "info_coinT_00"): "522"}
        reader, said = Cafe(), []
        reader.detect = lambda mem: True
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        for texts in (shop, goat, {name: "To Museum"}, shop):
            reader.texts = FakeTexts(texts)
            for _ in range(8):
                step([reader], None, ctx)
        self.assertEqual(ctx.errors, {})
        self.assertEqual(said, [
            "Shop, you have 3 Flow Balls, 522 coins",
            "Feed Goat, LV 1, you have 19 turnips, 0 silver turnips, 1 gold turnip, 522 coins",
            "To Museum", "Shop, you have 3 Flow Balls, 522 coins"])

    def test_the_shop_says_what_its_numbers_are(self):
        # texts as in the recording "2026-12-28 shop"
        from game import shop
        from screens.shop import Shop
        self.addCleanup(setattr, shop, "shelf", shop.shelf)
        name, price, about = (1, "titleT_gateU"), (1, "titleT_gateL"), (2, "itemT")
        shelf, have = (3, "coutT"), (4, "noriT")
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        secret = {name: "???", price: "8", about: "This one is still a secret."}
        for positions, said_wanted in (
                (True, ["Bouncy Road, 5 Flow Balls, 1 of 3, See?, shelf 1 of 6, you have 3 Flow Balls",
                        "???, 8 Flow Balls, 2 of 3, This one is still a secret.",
                        "???, 8 Flow Balls, 3 of 3, This one is still a secret.",
                        "Karate, 1 Flow Ball, 1 of 3, Punch!, shelf 2 of 6",
                        "Sold out., Thank you., you have 2 Flow Balls"]),
                (False, ["Bouncy Road, 5 Flow Balls, See?, you have 3 Flow Balls",      # no shelf either
                         "???, 8 Flow Balls, This one is still a secret.",
                         "???, 8 Flow Balls, This one is still a secret.",
                         "Karate, 1 Flow Ball, Punch!",
                         "Sold out., Thank you., you have 2 Flow Balls"])):
            reader, said = Shop(), []
            reader.detect = lambda mem: True
            ctx = Context(speech, lambda text: None, None)
            ctx.words, ctx.menu = words.WORDS, Menu([])
            ctx.menu.positions.value = positions
            for at, texts in (
                    ((0, 0), {name: "Bouncy Road", price: "5", shelf: "1 / 6", have: "×3", about: "See?"}),
                    ((0, 1), {**secret, shelf: "1 / 6", have: "×3"}),
                    ((0, 2), {**secret, shelf: "1 / 6", have: "×3"}),
                    ((1, 0), {shelf: "2 / 6", have: "×3"}),       # sliding
                    ((1, 0), {name: "Karate", price: "1", shelf: "2 / 6", have: "×3", about: "Punch!"}),
                    ((1, 0), {name: "Sold out.", shelf: "2 / 6", have: "×2", about: "Thank you."})):
                shop.shelf = lambda mem, at=at: ("flow_balls", *at, 3)
                reader.texts = FakeTexts(texts)
                for _ in range(8):
                    step([reader], None, ctx)
            self.assertEqual(ctx.errors, {})
            self.assertEqual(said, said_wanted)

    def test_a_part_that_comes_later_does_not_cut_off_the_name(self):
        # in the menus the name is said after two polls: what shows only
        # then is added to it
        badge, museum, about = {(1, "nameT"): "Badge"}, {(1, "titleT"): "Mascot"}, {(1, "explainT"): "Cute."}
        self.assertEqual(self.play(badge, museum, {**museum, **about}),
                         [("Badge", True), ("Mascot", True), ("Cute.", False)])

    def test_a_menus_texts_come_sooner_but_talk_does_not(self):
        name, talk = {(1, "titleT"): "Dog Ninja"}, {(1, "T_window"): "Whoa!"}
        self.assertEqual(self.polls_until_said(name), 5)
        scene.is_menu = lambda mem: True
        self.assertEqual(self.polls_until_said(name), 2)
        self.assertEqual(self.polls_until_said(talk), 5)

    def test_a_picture_without_its_box_is_not_said(self):
        from screens import everything
        everything.PICTURES = {"rating": (lambda mem: "Superb", "titleT")}
        self.assertEqual(self.play({(1, "towerT"): "Lush Tower"}), [("Lush Tower", True)])

    def test_typed_dialogue_says_only_what_is_new(self):
        w = (1, "T_window")
        self.assertEqual(self.play({w: "Oh!"}, {w: "Oh! Hello!"}, {w: "Bye."}),
                         [("Oh!", True), ("Hello!", False), ("Bye.", True)])

    def test_added_text_waits_and_changed_text_cuts_off(self):
        a, b = (1, "explain"), (1, "title")
        self.assertEqual(self.play({a: "Punch."}, {a: "Punch.", b: "Karate Man"}, {a: "Fill."}),
                         [("Punch.", True), ("Karate Man", False), ("Fill.", True)])

    def test_after_a_game_the_results_and_the_next_text_wait(self):
        # as in the recording "2026-11-27 score": each line takes the place of the one before
        a = (1, "text")
        polls = []
        scene.ready = lambda mem: polls.append(mem) or True     # asked once every poll
        scene.is_results = lambda mem: len(polls) <= 24         # the first three of the texts
        self.assertEqual(self.play({a: "Skill Star Bonus!"}, {a: "No-Miss Bonus!"}, {a: "Let's roll!"},
                                   {a: "LumBEARjack"}, {a: "Flipper-Flop"}),
                         [("Skill Star Bonus!", False), ("No-Miss Bonus!", False), ("Let's roll!", False),
                          ("LumBEARjack", False), ("Flipper-Flop", True)])

    def test_coins_only_when_they_change(self):
        m, a = (1, "moneyT"), (1, "explain")
        # (the coins gone for 8 polls only blinked: "Punch." isn't cut off)
        self.assertEqual(self.play({m: "6", a: "Punch."}, {a: "Punch."}, {m: "6", a: "Punch."},
                                   {m: "12", a: "Punch."}),
                         [("Punch.", True), ("12 coins", False)])

    def test_a_text_that_blinks_is_said_once(self):
        # "Go for Perfect!" goes off for a third of a second, twice
        b, w = (1, "TextBox_00"), (2, "T_window")
        self.assertEqual(self.play({b: "Go for Perfect!"}, {}, {b: "Go for Perfect!"}, {},
                                   {b: "Go for Perfect!"}),
                         [("Go for Perfect!", True)])
        # gone for longer than a blink: said again when it comes back
        self.assertEqual(self.play({b: "Go for Perfect!"}, {}, {}, {}, {b: "Go for Perfect!"}),
                         [("Go for Perfect!", True), ("Go for Perfect!", True)])
        # something new while a text is away still cuts off
        self.assertEqual(self.play({b: "Go for Perfect!"}, {w: "Hi."}),
                         [("Go for Perfect!", True), ("Hi.", True)])

    def test_a_screen_that_cannot_be_read(self):
        # for a moment, while the game builds it: a log line; for longer: a mistake
        def fail(mem):
            raise RetroArchError("read 08001234 failed")
        for polls, errors in ((Everything.BUILDING, 0), (Everything.BUILDING + 5, 1)):
            log = []
            reader = Everything()
            reader.texts = types.SimpleNamespace(read=fail)
            ctx = Context(types.SimpleNamespace(say=lambda words, interrupt=True: None), log.append, None)
            for _ in range(polls):
                step([reader], None, ctx)
            self.assertEqual(len([line for line in log if "can't be read yet" in line]), 1)
            self.assertEqual(len(ctx.errors), errors)

    def test_the_rest_waits_while_someone_talks(self):
        w, a = (1, "T_window"), (2, "explain")
        self.assertEqual(self.play({w: "Hi."}, {w: "Hi.", a: "Badminton."}, {a: "Badminton."}),
                         [("Hi.", True), ("Badminton.", True)])


if __name__ == "__main__":
    unittest.main()
