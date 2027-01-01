"""Someone talking (screens/talk_line.py and the talk box in game/talk.py), on a
small made-up memory. The words of the boxes are made up too."""

import os
import sys
import types
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import made_up  # noqa: E402
from made_up import HAVE_GAME, HEAP, SCENE, box  # noqa: E402

if HAVE_GAME:
    import system
    import strings
    from game import layers, medals, panes, scene, talk
    from verticalblank.context import Context
    from verticalblank.step import step
    from screens.after_results import AFTER_RESULTS
    from screens.menu import Menu
    from screens.other_text import OtherText
    from screens.talk_line import TalkLine
    from test_menus import Memory
    from test_other_text import FakeTexts
    V = system.VERSION

BOX_AT, PANE_AT = HEAP + 0x9000, HEAP + 0xA000


class Place(Menu if HAVE_GAME else object):
    """A menu with one place."""
    name = "place"

    def detect(self, mem):
        return True

    def at(self, mem):
        return 1

    def parts(self, mem, ctx, at):
        return ["Shop"]


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class TalkTests(unittest.TestCase):
    def setUp(self):
        self.beside, self.text = layers.beside, panes.text
        self.shown = {}         # box -> words, on the talk's screen
        for owner, name, new in ((panes, "is_pane", lambda mem, pane: pane == PANE_AT),
                                 (panes, "name", lambda mem, pane: "T_window"),
                                 (panes, "text", lambda mem, pane: self.shown.get("T_window", "")),
                                 (layers, "beside", lambda mem, pane, name: self.shown.get(name, "")),
                                 (scene, "ready", lambda mem: True),
                                 (scene, "is_results", lambda mem: False),
                                 (medals, "tower_ending_coming", lambda mem: False),
                                 (AFTER_RESULTS, "waiting", False)):
            self.addCleanup(setattr, owner, name, getattr(owner, name))
            setattr(owner, name, new)
        strings.LANGUAGE.now = lambda mem: "EN"
        self.addCleanup(lambda: strings.LANGUAGE.__dict__.pop("now"))
        self.said = []
        speech = types.SimpleNamespace(say=lambda text, interrupt=True: self.said.append((text, interrupt)))
        self.ctx = Context(speech, lambda text: None, None)
        self.memory = Memory(V.CAFE_SCENE)
        self.memory.put((BOX_AT + talk.PANE, PANE_AT), (PANE_AT, V.CAFE_SCENE), (SCENE, V.CAFE_SCENE))
        self.memory.put(*((BOX_AT + talk.LABEL + n, code) for n, code in enumerate(b"map_stage_gr05_intro")), size=1)
        self.memory.put((BOX_AT + talk.TYPES, 1), size=1)

    def box(self, step_now, shown=1, typed=1, paused=0):
        self.memory.put((talk.BOX, BOX_AT), (BOX_AT + talk.SHOWN, shown))
        self.memory.put((BOX_AT + talk.STEP, step_now), (BOX_AT + talk.PAUSED, paused), size=1)
        self.memory.put((BOX_AT + talk.TYPED, typed), size=2)

    def polls(self, screens, count=1):
        del self.said[:]
        for _ in range(count):
            step(screens, self.memory.now(), self.ctx)
        self.assertEqual(self.ctx.errors, {})
        return list(self.said)

    def test_each_line_once_and_as_it_starts(self):
        screens = [TalkLine()]
        self.shown = {"T_name": "Hairold", "T_window": "Hi!"}
        self.box(1, shown=0, typed=0)
        self.assertEqual(self.polls(screens, 3), [])            # the box opens
        self.box(3, typed=0)
        self.assertEqual(self.polls(screens, 3), [])            # not written yet
        self.box(3)
        self.assertEqual(self.polls(screens), [("Hairold, Hi!", True)])
        self.box(4, typed=50)
        self.assertEqual(self.polls(screens, 5), [])
        self.box(2)
        self.assertEqual(self.polls(screens, 5), [])
        self.box(3, shown=2)
        self.assertEqual(self.polls(screens), [("Hi!", True)])  # the same words, but another line
        self.shown = {"T_name": "Tibby", "T_window": "Oh."}
        self.box(3, shown=3)
        self.assertEqual(self.polls(screens), [("Tibby, Oh.", True)])

    def test_a_line_that_asks_is_said_before_its_answers(self):
        self.shown = {"T_name": "Rupert", "T_window": "Eh?"}
        self.box(2)
        self.polls([TalkLine()])
        self.box(talk.ASKS)
        self.assertEqual(self.polls([TalkLine()], 1), [("Rupert, Eh?", True)])
        self.assertIsNone(talk.box(self.memory.now()))      # and a skip leaves it alone

    def test_a_name_that_still_fades_in(self):
        panes.text = self.text
        memory = made_up.Memory(V.LIST_SCENE)
        screen, = memory.screens((1, [box("T_name", "Tibby"), box("T_window", "Huh?")]))
        name, line = (screen + 0x100 + 0x200 * n for n in (1, 2))
        memory.put((name + layers.FLAGS + 1, 0), size=1)        # not to be seen yet
        self.assertEqual(self.beside(memory.now(), line, "T_name"), "Tibby")
        memory.put((name + layers.FLAGS, 0), size=1)            # a speaker without a name
        self.assertEqual(self.beside(memory.now(), line, "T_name"), "")

    def test_a_second_talk_says_the_name_again(self):
        screens = [TalkLine()]
        self.shown = {"T_name": "Hairold", "T_window": "Hi!"}
        self.box(3)
        self.polls(screens)
        self.memory.put((talk.BOX, 0))
        self.polls(screens)
        self.box(3)
        self.assertEqual(self.polls(screens), [("Hairold, Hi!", True)])

    def test_the_rest_waits_and_a_menu_says_its_place_again(self):
        place, talking = Place(), TalkLine()
        place.rest.texts = FakeTexts({(2, "T_to_shop"): "Café"})
        screens = [talking, place]
        self.assertEqual(self.polls(screens, 8), [("Shop", True), ("Café", False)])
        self.shown = {"T_window": "Hi!"}
        place.rest.texts = FakeTexts({(2, "T_to_shop"): "Open Map", (1, "T_window"): "Hi!"})
        for step_now in (1, 3, 4, 6):
            self.box(step_now)
            self.assertEqual(self.polls(screens, 8), [("Hi!", True)] if step_now == 3 else [])
        self.memory.put((talk.BOX, 0))
        place.rest.texts = FakeTexts({(2, "T_to_shop"): "Open Map"})
        self.assertEqual(self.polls(screens, 8), [("Shop", True), ("Open Map", False)])

    def test_after_a_games_results_the_first_line_waits(self):
        AFTER_RESULTS.waiting = True
        self.shown = {"T_window": "Hi!"}
        self.box(3)
        self.assertEqual(self.polls([TalkLine()]), [("Hi!", False)])
        self.assertFalse(AFTER_RESULTS.waiting)

    def test_a_practice_is_left_to_the_general_reader(self):
        # the game's script writes the lines itself: opening, and paused
        reader = OtherText()
        reader.texts = FakeTexts({(1, "T_window"): "Attention!"})
        self.shown = {"T_window": "Attention!"}
        self.box(1, shown=0, typed=0, paused=1)
        self.assertEqual(self.polls([TalkLine(), reader], 8), [("Attention!", True)])

    def test_between_the_lines_of_a_cutscene_the_credits_are_said(self):
        self.memory.put(*((BOX_AT + talk.LABEL + n, code) for n, code in enumerate(b"map_demo_end\0")), size=1)
        reader = OtherText()
        reader.texts = FakeTexts({(1, "T_window"): "Farewell.", (2, "T_staff"): "Music"})
        self.shown = {"T_window": "Farewell."}
        screens = [TalkLine(), reader]
        self.box(3)
        self.assertEqual(self.polls(screens, 8), [("Farewell.", True)])
        self.box(2)
        self.assertEqual(self.polls(screens, 8), [("Music", True)])


if __name__ == "__main__":
    unittest.main()
