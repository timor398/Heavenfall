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
    from retroaccess.memory import LiveMemory
    from retroaccess.runner import Context, step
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
        self.assertEqual(ctx.errors_reported, set())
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
        has_cursor = scene.has_cursor
        scene.has_cursor = lambda mem: False
        self.addCleanup(lambda: setattr(scene, "has_cursor", has_cursor))
        from game import talk
        box_name = talk.box_name
        talk.box_name = lambda mem: None
        self.addCleanup(lambda: setattr(talk, "box_name", box_name))
        from game import medals
        coming = medals.tower_ending_coming
        medals.tower_ending_coming = lambda mem: False
        self.addCleanup(lambda: setattr(medals, "tower_ending_coming", coming))
        from screens import everything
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
        self.assertEqual(ctx.errors_reported, set())
        return said

    def test_while_an_event_plays_only_talk_is_said(self):
        scene.ready = lambda mem: False
        talk = {(1, "T_name"): "Donna", (1, "T_window"): "Whoa!"}
        list_texts = {(2, "explainT_game"): "Chameleons...", (2, "stageT"): "Donut Land"}
        self.assertEqual(self.play(list_texts, {**list_texts, **talk}, list_texts),
                         [("Donna, Whoa!", True)])

    def test_a_talk_in_a_box_of_its_own_is_said_during_an_event(self):
        # the Perfect Campaign notice: the game's talk types into campaignT
        # while the tower counts as an event playing (seen live 2026-12-06)
        from game import talk
        scene.ready = lambda mem: False
        talk.box_name = lambda mem: "campaignT"
        tower = {(2, "titleT"): "Barbershop Remix", (2, "stageT"): "Barbershop Tower"}
        notice = {(3, "campaignT"): "Right now, Challenge Land is hosting the Perfect Campaign, Rhythm Tweezers!"}
        self.assertEqual(self.play({**tower, **notice}),
                         [("Right now, Challenge Land is hosting the Perfect Campaign, Rhythm Tweezers!", True)])

    def test_nothing_while_a_towers_ending_is_coming(self):
        # the remix's page shows for a second before the tower's ending talk
        # (2026-12-06): not read
        from game import medals
        medals.tower_ending_coming = lambda mem: True
        page = {(2, "titleT"): "Barbershop Remix", (2, "record_scoreT"): "High Score: 94"}
        self.assertEqual(self.play(page), [])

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

    def test_a_games_high_score_comes_again_with_its_name(self):
        # two games in a tower with the same high score: said with each
        t, h = (1, "titleT"), (2, "record_scoreT")     # on two screens, as in a tower
        self.assertEqual(self.play({t: "Spaceball", h: "High Score: 93"},
                                   {t: "Dog Ninja", h: "High Score: 93"}),
                         [("Spaceball, High Score: 93", True), ("Dog Ninja, High Score: 93", True)])

    def test_the_shops_coins_come_again_after_a_quick_look_beside_it(self):
        # the name is hidden while the places slide (seen live 2026-12-28)
        n, c = (1, "titleT_game1"), (1, "info_coinT_02")
        shop, museum = {n: "Shop", c: "372"}, {n: "To Museum"}
        self.assertEqual(self.play(shop, {c: "372"}, museum, {}, shop),
                         [("Shop, 372", True), ("To Museum", True), ("Shop, 372", True)])

    def test_a_price_is_not_said_while_its_name_slides(self):
        scene.has_cursor = lambda mem: True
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

    def test_a_cursors_texts_come_sooner_but_talk_does_not(self):
        name, talk = {(1, "titleT"): "Dog Ninja"}, {(1, "T_window"): "Whoa!"}
        self.assertEqual(self.polls_until_said(name), 5)
        scene.has_cursor = lambda mem: True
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

    def test_coins_only_when_they_change(self):
        m, a = (1, "moneyT"), (1, "explain")
        # (the coins gone for 8 polls only blinked: "Punch." isn't cut off)
        self.assertEqual(self.play({m: "6", a: "Punch."}, {a: "Punch."}, {m: "6", a: "Punch."},
                                   {m: "12", a: "Punch."}),
                         [("Punch.", True), ("12 coins", False)])

    def test_a_text_that_blinks_is_said_once(self):
        # "Go for Perfect!" off for a third of a second, twice (2026-12-06)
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

    def test_the_rest_waits_while_someone_talks(self):
        w, a = (1, "T_window"), (2, "explain")
        self.assertEqual(self.play({w: "Hi."}, {w: "Hi.", a: "Badminton."}, {a: "Badminton."}),
                         [("Hi.", True), ("Badminton.", True)])


if __name__ == "__main__":
    unittest.main()
