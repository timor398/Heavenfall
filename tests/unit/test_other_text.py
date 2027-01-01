"""The general reader: on made-up screens, and what it says for a row of
situations. And the game's text codes."""

import os
import sys
import types
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from made_up import HAVE_GAME, SCENE, Memory, box  # noqa: E402

if HAVE_GAME:
    import settings
    import system
    import strings
    from game import messages, layers, panes, scene
    from verticalblank import systems
    from verticalblank.context import Context
    from verticalblank.memory import LiveMemory
    from settings import MENU
    from verticalblank.step import step
    from verticalblank.systems import EmulatorError
    from screens.other_text import OtherText


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class ScreenTests(unittest.TestCase):
    """From the panes in memory to what is said."""

    def setUp(self):
        strings.LANGUAGE.now = lambda mem: "EN"
        self.addCleanup(lambda: strings.LANGUAGE.__dict__.pop("now"))
        self.screens = [OtherText()]

    def said(self, memory, polls=20):
        said, mem = [], memory.now()
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        for _ in range(polls):
            step(self.screens, mem, ctx)
        self.assertEqual(ctx.errors, {})
        return said

    def game_list(self):
        """The game list's boxes and places, two of them loaded but hidden."""
        memory = Memory(system.VERSION.LIST_SCENE)
        memory.screens(
            (2, [box("T_to_map", "Open Map", (0, -104))]),
            (1, [box("titleT_game1", "Fillbots", (-47, 74))]),
            (2, [box("T_to_shop", "Café", shown=False), box("T_to_treasure", "Challenges", shown=False),
                 box("stageT", "Honeybee Land", (0, -66)), box("explainT_game", "This factory builds robots.", (0, 66)),
                 box("record_scoreT", "High Score: ---", (0, -12))]),
            (1, [box("moneyT", "6", (168, -109))]))
        return memory

    def test_a_page_is_said_once_from_top_to_bottom_without_what_is_hidden(self):
        said = self.said(self.game_list())
        self.assertEqual(len(said), 1)      # everything once, together
        self.assertTrue(said[0].startswith("Fillbots, "), said)
        self.assertIn("This factory builds robots., High Score: ---, Honeybee Land", said[0])
        for hidden in ("Café", "Challenges"):
            self.assertNotIn(hidden, said[0])

    def test_the_game_list_waits_until_it_is_in_hand(self):
        memory = self.game_list()
        for busy in (1, 0x101):     # coming in, an event playing
            memory.put((SCENE + 0x200, busy))
            self.assertEqual(self.said(memory), [])
        memory.put((SCENE + 0x200, 0))
        self.assertEqual(len(self.said(memory)), 1)

    def test_the_coins_key(self):
        from keys import say_coins
        for memory, want in ((self.game_list(), ["6 coins"]), (Memory(system.VERSION.TITLE_SCENE), [])):
            said = []
            say_coins(memory.now(), types.SimpleNamespace(say=said.append, log=lambda text: None))
            self.assertEqual(said, want)

    def test_the_flow_balls_key(self):
        from game import medals
        from keys import say_flow_balls
        from made_up import SAVE
        for kind, number, want in ((system.VERSION.LIST_SCENE, 3, ["3 Flow Balls"]), (system.VERSION.LIST_SCENE, 1, ["1 Flow Ball"]),
                                   (system.VERSION.LIST_SCENE, 0, ["0 Flow Balls"]), (system.VERSION.TITLE_SCENE, 3, [])):
            memory, said = Memory(kind), []
            memory.put((SAVE + medals.FILE, 1))
            memory.put((SAVE + medals.FILE_SIZE + medals.FLOW_BALLS, number), size=2)
            say_flow_balls(memory.now(), types.SimpleNamespace(say=said.append, log=lambda text: None))
            self.assertEqual(said, want)

    def test_not_a_screen_that_is_off_or_waits_out_of_view(self):
        memory = Memory(system.VERSION.TITLE_SCENE)
        _title, files, _pause, _beside = memory.screens(
            (1, [box("T_press", "Press A!", (0, -80))]), (1, [box("T_file_top", "Select save data!", (0, 104))]),
            (2, [box("T_top_00", "Pause!", scale=0.0)]), (2, [box("T_far", "Far away", (400, 0))]))
        memory.put((files + layers.ON, 0), size=1)
        self.assertEqual(self.said(memory), ["Press A!"])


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


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class LanguageTests(unittest.TestCase):
    def test_every_language_is_told_from_its_text(self):
        texts = strings.LANGUAGE.__class__
        from game import language
        found = language.texts()
        self.assertEqual(sorted(found), sorted(messages.FOLDERS.values()))
        start, size = system.SYSTEM.regions["heap"]
        for code, data in found.items():
            heap = bytearray(size)
            heap[0x1000:0x1000 + len(data)] = data
            mem = LiveMemory(systems.RomFile([(start, bytes(heap))]).read)
            self.assertEqual(texts().now(mem), code)


class FakeTexts:
    now = None      # what shows, of the last one made

    def __init__(self, texts):
        self.texts = FakeTexts.now = texts

    def read(self, mem):
        return self.texts


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class SayingTests(unittest.TestCase):
    """What is said for a row of situations: (words, cuts off?)."""

    def setUp(self):
        strings.LANGUAGE.now = lambda mem: "EN"
        self.addCleanup(lambda: strings.LANGUAGE.__dict__.pop("now"))
        ready = scene.ready
        scene.ready = lambda mem: True
        self.addCleanup(lambda: setattr(scene, "ready", ready))
        self.addCleanup(setattr, scene, "is_results", scene.is_results)
        scene.is_results = lambda mem: False
        from game import talk
        self.addCleanup(setattr, talk, "boxes", talk.boxes)
        talk.boxes = lambda mem: set()
        from screens.after_results import AFTER_RESULTS
        self.addCleanup(setattr, AFTER_RESULTS, "waiting", False)
        from game import animations
        self.addCleanup(setattr, animations, "playing", animations.playing)
        animations.playing = lambda mem, screen: {}
        from game import medals
        coming = medals.tower_ending_coming
        medals.tower_ending_coming = lambda mem: False
        self.addCleanup(lambda: setattr(medals, "tower_ending_coming", coming))
        from game import rhythm
        self.addCleanup(setattr, rhythm, "playing", rhythm.playing)
        rhythm.playing = lambda mem: False
        from screens import other_text
        for setting in (settings.BUBBLES, settings.HINTS, settings.SAVING):
            self.addCleanup(setattr, setting, "value", setting.value)
        from game import money
        OtherText.counts.clear()    # shared by the screens: nothing left of another test
        self.counting = set()       # the amounts from which the game still counts on
        self.real_counting = money.counting
        self.addCleanup(setattr, money, "counting", money.counting)
        money.counting = lambda mem, screen, name: name == "moneyT" and FakeTexts.now[screen, name] in self.counting
        pictures = other_text.PICTURES
        other_text.PICTURES = {}
        self.addCleanup(lambda: setattr(other_text, "PICTURES", pictures))

    def play(self, *situations):
        said = []
        speech = types.SimpleNamespace(
            say=lambda words, interrupt=True: said.append((words, interrupt)))
        ctx = Context(speech, lambda text: None, None)
        reader = OtherText()
        for texts in situations:
            reader.texts = FakeTexts(texts)
            for _ in range(8):
                step([reader], None, ctx)
        self.assertEqual(ctx.errors, {})
        return said

    def test_nothing_while_an_event_plays(self):
        scene.ready = lambda mem: False
        self.assertEqual(self.play({(2, "explainT_game"): "Chameleons...", (2, "stageT"): "Donut Land"}), [])

    def test_nothing_while_a_towers_ending_is_coming(self):
        # the remix's page shows for a second before the tower's ending talk
        from game import medals
        medals.tower_ending_coming = lambda mem: True
        page = {(2, "titleT"): "Barbershop Remix", (2, "record_scoreT"): "High Score: 94"}
        self.assertEqual(self.play(page), [])

    def test_bubbles_in_the_real_game_are_a_setting(self):
        from game import rhythm
        from settings import BUBBLES
        bubble, banner = (1, "window_T"), (1, "TextBox_00")
        shown = {bubble: "Yay!", banner: "Go for Perfect!"}
        for on, playing, said in ((True, True, "Yay!, Go for Perfect!"),
                                  (False, True, "Go for Perfect!"),     # not the game's own bubble
                                  (False, False, "Yay!, Go for Perfect!")):     # the practice
            BUBBLES.value = on
            rhythm.playing = lambda mem, playing=playing: playing
            self.assertEqual(self.play(shown), [(said, True)])

    def test_the_factorys_number_is_one_of_the_bubbles(self):
        from game import rhythm
        from settings import BUBBLES
        rhythm.playing = lambda mem: True
        for name in ("one_00", "two_00"):        # Fillbots, the short and the long game
            BUBBLES.value = True
            self.assertEqual(self.play({(1, name): "1"}), [("1", True)])
            BUBBLES.value = False
            self.assertEqual(self.play({(1, name): "1"}), [])

    def test_what_a_practice_counts_is_a_setting(self):
        from game import rhythm
        from settings import PRACTICE_COUNT
        self.addCleanup(setattr, PRACTICE_COUNT, "value", True)
        self.addCleanup(setattr, rhythm, "practicing", rhythm.practicing)
        practice = ({(1, "T_String"): "1 more time!", (1, "T_String_OL"): "1 more time!"}, {(1, "clearT"): "Clear"},
                    {(1, "window_T"): "Great!"})
        rhythm.practicing = lambda mem: True
        self.assertEqual([words for words, _ in self.play(*practice)], ["1 more time!", "Clear", "Great!"])
        PRACTICE_COUNT.value = False
        self.assertEqual([words for words, _ in self.play(*practice)], ["Great!"])
        rhythm.practicing = lambda mem: False       # a gate's, after the real game
        self.assertEqual(self.play({(1, "clearT"): "Game Clear!"}), [("Game Clear!", True)])

    def test_the_touch_buttons_are_a_setting_of_their_own(self):
        from settings import HINTS, TOUCH_BUTTONS
        self.addCleanup(setattr, TOUCH_BUTTONS, "value", True)
        page = {(2, "T_to_shop"): "Café", (2, "T_to_map"): "Open Map", (2, "operationT"): "B Back"}
        self.assertTrue(HINTS.value)
        self.assertEqual(self.play(page), [("Café, Open Map, B Back", True)])
        TOUCH_BUTTONS.value = False
        self.assertEqual(self.play(page), [("B Back", True)])

    def test_the_hints_and_saving_are_settings_of_their_own(self):
        from settings import BUBBLES, HINTS, SAVING
        title = {(1, "logo_00"): "Karate Man", (2, "T_x"): "X: Play game", (2, "T_a"): "A: Practice"}
        for bubbles in (True, False):
            BUBBLES.value = bubbles
            HINTS.value = True
            self.assertEqual(self.play(title), [("Karate Man, X: Play game, A: Practice", True)])
            self.assertEqual(self.play({(2, "T_save"): "Saving..."}), [("Saving...", True)])
            HINTS.value = False
            self.assertEqual(self.play(title), [("Karate Man", True)])
            self.assertEqual(self.play({(2, "operationT"): "B Exit Café"}), [])
            self.assertEqual(self.play({(2, "T_save"): "Saving..."}), [("Saving...", True)])
            SAVING.value = False
            self.assertEqual(self.play({(2, "T_save"): "Saving..."}), [])
            SAVING.value = True
            # what a practice says to press is always read
            self.assertEqual(self.play({(1, "window_T"): "Press A to punch!"}), [("Press A to punch!", True)])

    def test_a_place_come_back_to_quickly_is_said_again(self):
        # Challenge Land: from the entrance to the campaign and back within a second
        entrance, campaign = {(1, "titleT_game2"): "Entrance"}, {(1, "titleT_game1"): "Campaign"}
        self.assertEqual(self.play(entrance, campaign, entrance, campaign),
                         [("Entrance", True), ("Campaign", True), ("Entrance", True), ("Campaign", True)])

    def test_practice_lines_the_game_says_itself_follow_the_setting(self):
        from settings import BUBBLES
        count = {(1, "window_T"): "One flipper-roll!"}
        for on, said in ((True, [("One flipper-roll!", True)]), (False, [])):
            BUBBLES.value = on
            self.assertEqual(self.play(count), said)
        self.assertEqual(self.play({(1, "window_T"): "Very nice."}), [("Very nice.", True)])

    def test_the_challenge_trains_page_waits_for_the_next_game(self):
        # after "Clear!" the page is still the one of the game just played
        # and the page of each game is said whole, also with the same words
        from game import challenge
        from screens.challenge_train import ChallengeTrain
        self.addCleanup(setattr, challenge, "stop", challenge.stop)
        name = (1, "titleT_game1")
        page = {name: "Karate Man", (2, "ruleT"): "Score Goal"}
        reader, said = ChallengeTrain(), []
        reader.detect = lambda mem: True
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append((words, interrupt)))
        ctx = Context(speech, lambda text: None, None)
        ctx.strings, ctx.menu = strings.STRINGS, MENU
        two = challenge.Stop(1, 0, 2)
        for stop, texts in ((None, page), (None, {**page, (1, "goalT"): "Goal!"}),
                            (two, {**page, name: "Spaceball"}), (two._replace(which=1), {**page, name: "Marchers"}),
                            (challenge.Stop(2, 0, 1), {**page, name: "Marchers"})):
            challenge.stop = lambda mem, stop=stop: stop
            reader.texts = FakeTexts(texts)
            for _ in range(8):
                step([reader], None, ctx)
        self.assertEqual(ctx.errors, {})
        self.assertEqual([words for words, _ in said],
                         ["Goal!", "Spaceball, 1 of 2, Score Goal", "Marchers, 2 of 2, Score Goal",
                          "Marchers, Score Goal"])
        self.assertTrue(said[2][1] and said[3][1])

    def test_a_number_drawn_as_a_picture_follows_its_word(self):
        from screens import other_text
        shown = {"score": None}
        other_text.PICTURES = {"score": (lambda mem: shown["score"], None)}
        said = []
        speech = types.SimpleNamespace(
            say=lambda words, interrupt=True: said.append((words, interrupt)))
        ctx = Context(speech, lambda text: None, None)
        reader = OtherText()
        reader.texts = FakeTexts({(1, "T_hiscore"): "High Score"})
        for score in (None, "93"):
            shown["score"] = score
            for _ in range(8):
                step([reader], None, ctx)
        self.assertEqual(said, [("High Score", True), ("93", False)])

    def test_a_picture_follows_its_box_each_time(self):
        # a game's result after its name on the game list, also when the next
        # game has the same result
        from screens import other_text
        other_text.PICTURES = {"rating": (lambda mem: "Superb", "titleT_game1")}
        said = []
        speech = types.SimpleNamespace(
            say=lambda words, interrupt=True: said.append((words, interrupt)))
        ctx = Context(speech, lambda text: None, None)
        reader = OtherText()
        for name in ("Karate Man", "Fillbots"):
            reader.texts = FakeTexts({(1, "titleT_game1"): name, (1, "explainT_game"): name + "!"})
            for _ in range(8):
                step([reader], None, ctx)
        self.assertEqual(said, [("Karate Man, Superb, Karate Man!", True),
                                ("Fillbots, Superb, Fillbots!", True)])

    def polls_until_said(self, texts):
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        reader = OtherText()
        reader.texts = FakeTexts(texts)
        polls = 0
        while not said and polls < 20:
            step([reader], None, ctx)
            polls += 1
        return polls

    def test_a_part_that_comes_later_does_not_cut_off_the_name(self):
        # the name is said after two polls: what shows only then is added to it
        badge, museum, about = {(1, "nameT"): "Badge"}, {(1, "titleT"): "Mascot"}, {(1, "explainT"): "Cute."}
        self.assertEqual(self.play(badge, museum, {**museum, **about}),
                         [("Badge", True), ("Mascot", True), ("Cute.", False)])

    def test_a_text_is_said_at_the_second_poll(self):
        self.assertEqual(self.polls_until_said({(1, "titleT"): "Dog Ninja"}), 2)

    def test_a_picture_without_its_box_is_not_said(self):
        from screens import other_text
        other_text.PICTURES = {"rating": (lambda mem: "Superb", "titleT")}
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
        # (coins that go off don't cut off "Punch.")
        self.assertEqual(self.play({m: "6", a: "Punch."}, {a: "Punch."}, {m: "6", a: "Punch."},
                                   {m: "12", a: "Punch."}),
                         [("Punch.", True), ("12 coins", False)])

    def test_coins_that_are_counted_up_are_said_at_the_end(self):
        m, a = (1, "moneyT"), (1, "explain")
        self.counting = {"7", "8", "9"}
        self.assertEqual(self.play({m: "6", a: "Punch."}, {m: "7", a: "Punch."}, {m: "8", a: "Kick."},
                                   {m: "9", a: "Kick."}, {m: "10", a: "Kick."}, {m: "10", a: "Kick."}),
                         [("Punch.", True), ("Kick.", True), ("10 coins", False)])

    def test_when_the_money_is_counted(self):
        from game import layers, money
        self.addCleanup(setattr, layers, "screens", layers.screens)
        layers.screens = lambda mem: []
        screen = 0x31000000
        values = {screen: money.KIND, screen + 0x54: 3, screen + 0x64: 0, screen + 0x100: money.KIND + 4}
        mem = types.SimpleNamespace(u32=values.__getitem__)
        self.assertEqual([self.real_counting(mem, *at) for at in (
            (screen, "moneyT"), (screen, "noriT"), (screen, "goatT"), (screen + 0x100, "moneyT"))],
            [True, False, False, False])

    def test_coins_that_fall_after_a_game_are_counted_when_the_last_one_landed(self):
        from game import layers, money
        self.addCleanup(setattr, layers, "screens", layers.screens)
        screen, falling, coins = 0x31000000, 0x32000000, (0x33000000, 0x33001000, 0x33002000)
        values = {screen: money.KIND, screen + 0x54: 0, screen + 0x64: 0, falling: money.FALLING, falling + 0x160: 3}
        values.update({falling + 0x98 + 4 * i: coin for i, coin in enumerate(coins)})
        layers.screens = lambda mem: [screen, falling]
        for landed, counting in ((0, False), (1, True), (2, True), (3, False)):
            flags = {coin + layers.FLAGS: 2 | (i >= landed) for i, coin in enumerate(coins)}
            mem = types.SimpleNamespace(u32=values.__getitem__, u8=flags.__getitem__)
            self.assertEqual(self.real_counting(mem, screen, "moneyT"), counting, landed)
            self.assertFalse(self.real_counting(mem, screen, "noriT"))

    def test_a_text_that_blinks_is_said_once(self):
        # "Go for Perfect!" goes off and on while its animation plays
        from game import animations
        b, w = (1, "TextBox_00"), (2, "T_window")
        shown = {b: "Go for Perfect!"}
        animations.playing = lambda mem, screen: {0: 6.0}
        self.assertEqual(self.play(shown, {}, shown, {}, shown), [("Go for Perfect!", True)])
        # something new while a text is away still cuts off
        self.assertEqual(self.play(shown, {w: "Hi."}), [("Go for Perfect!", True), ("Hi.", True)])
        # nothing plays: it is gone, and said again when it comes back
        animations.playing = lambda mem, screen: {}
        self.assertEqual(self.play(shown, {}, shown), [("Go for Perfect!", True), ("Go for Perfect!", True)])

    def test_an_animation_that_comes_round_did_not_bring_the_text_back(self):
        from game import animations
        for frames, gone_at in (((6, 20, 40), None),            # still in its first round
                                ((6, 40, 1, 5, 7), 7),          # round again, and still off
                                ((6, 20, None), None)):         # it stopped
            frames = list(frames)
            animations.playing = lambda mem, screen: {} if frames[0] is None else {0: frames[0]}
            hidden = animations.Hidden(None, 1)
            answers = []
            while len(frames) > 1:
                del frames[0]
                answers.append(hidden.for_good(None))
            self.assertEqual(answers[-1], frames[0] is None or gone_at is not None)
            self.assertFalse(any(answers[:-1]))

    def test_a_screen_that_cannot_be_read(self):
        # for a moment, while the game builds it: a log line; for longer: a mistake
        def fail(mem):
            raise EmulatorError("read 08001234 failed")
        for polls, errors in ((OtherText.BUILDING, 0), (OtherText.BUILDING + 5, 1)):
            log = []
            reader = OtherText()
            reader.texts = types.SimpleNamespace(read=fail)
            ctx = Context(types.SimpleNamespace(say=lambda words, interrupt=True: None), log.append, None)
            for _ in range(polls):
                step([reader], None, ctx)
            self.assertEqual(len([line for line in log if "can't be read yet" in line]), 1)
            self.assertEqual(len(ctx.errors), errors)


if __name__ == "__main__":
    unittest.main()
