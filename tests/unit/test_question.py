"""Yes/No questions and talk choices: what is said, and what waits. Heights
as seen in the game."""

import os
import sys
import types
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    from settings import MENU
    from verticalblank.context import Context
    from verticalblank.step import step
    from screens import question

UPPER, LOWER = -26.0, -56.0     # the answers' heights (No, Yes)


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class QuestionTests(unittest.TestCase):
    def test_the_answer_level_with_the_arrow(self):
        answers = [("confirmUT", UPPER), ("confirmDT", LOWER)]
        self.assertEqual(question.chosen(-26.0, answers), "confirmUT")
        self.assertEqual(question.chosen(-56.0, answers), "confirmDT")
        self.assertIsNone(question.chosen(-41.0, answers))     # on its way

    def play(self, *arrow_heights, polls=4):
        """What is said while the arrow stands at each height in turn."""
        state = {"arrow": None}
        boxes = {"confirmT": "Wanna use 10 coins?", "confirmUT": "No", "confirmDT": "Yes"}
        heights = {"confirmUT": UPPER, "confirmDT": LOWER}
        fake = types.SimpleNamespace(
            place=lambda mem, pane: (0.0, state["arrow"] if pane == "menuU_arrow" else heights[pane]))
        text = types.SimpleNamespace(text=lambda mem, pane: boxes[pane])
        screen = question.Question()
        screen.find = lambda mem: ("box", {name: name for name in list(boxes) + ["menuU_arrow"]})
        old = question.layers, question.panes
        question.layers, question.panes = fake, text
        self.addCleanup(lambda: setattr(question, "layers", old[0]))
        self.addCleanup(lambda: setattr(question, "panes", old[1]))
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        ctx.menu = MENU
        for height in arrow_heights:
            state["arrow"] = height
            for _ in range(polls):
                step([screen], None, ctx)
        self.assertEqual(ctx.errors, {})
        return said

    def test_question_then_each_answer_once(self):
        self.assertEqual(self.play(UPPER, LOWER, UPPER),
                         ["Wanna use 10 coins?, No, 1 of 2", "Yes, 2 of 2", "No, 1 of 2"])

    def test_nothing_while_the_arrow_moves(self):
        self.assertEqual(self.play(UPPER, -41.0, LOWER),
                         ["Wanna use 10 coins?, No, 1 of 2", "Yes, 2 of 2"])


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class SystemQuestionTests(unittest.TestCase):
    """Which button is chosen, from the animations that are on."""

    def chosen(self, *on):
        from screens import system_question
        old = system_question.animations
        system_question.animations = types.SimpleNamespace(is_on=lambda mem, screen, number: number in on)
        try:
            return system_question.SystemQuestion().answer(None, "box", {})
        finally:
            system_question.animations = old

    def test_the_button_drawn_as_chosen(self):
        self.assertEqual(self.chosen(2, 6), "T_button_00")
        self.assertEqual(self.chosen(3, 5), "T_button_01")

    def test_none_once_a_button_is_pressed(self):
        self.assertIsNone(self.chosen(4, 6))
        self.assertIsNone(self.chosen(3, 7))


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class TalkChoiceTests(unittest.TestCase):
    """What is said: (words, cuts off?)."""

    def play(self, shown):
        from screens import talk_choice
        screen = talk_choice.TalkChoice()
        screen.answers = lambda mem: shown[0]
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append((words, interrupt)))
        ctx = Context(speech, lambda text: None, None)
        ctx.menu = MENU
        while shown:
            step([screen], None, ctx)
            shown.pop(0)
        self.assertEqual(ctx.errors, {})
        return said

    def test_the_answers_in_order_once(self):
        answers = ("You know it!", "Nope!")
        self.assertEqual(self.play([(answers, "You know it!")] * 5 + [((), None)]),
                         [("You know it!, Nope!", False)])

    def test_the_answers_wait_for_the_question_and_a_move_cuts_off(self):
        answers = ("I'll do it!", "Not right now...")
        shown = ([(answers, "I'll do it!")] * 5 + [(answers, "Not right now...")] * 5
                 + [(answers, "I'll do it!")] * 5 + [((), None)])
        self.assertEqual(self.play(shown),
                         [("I'll do it!, Not right now...", False), ("Not right now..., 2 of 2", True),
                          ("I'll do it!, 1 of 2", True)])

    def test_not_on_the_first_answer_says_where_it_is(self):
        answers = ("I'll do it!", "Not right now...")
        self.assertEqual(self.play([(answers, "Not right now...")] * 5),
                         [("I'll do it!, Not right now..., Not right now..., 2 of 2", False)])
