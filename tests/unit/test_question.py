"""Yes/No questions: which answer the arrow points at, and what is said.
Heights from the recording "2026-11-27 yes no up and down"."""

import os
import sys
import types
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
    from retroaccess.runner import Context, step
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
        screen.find = lambda mem: {name: name for name in list(boxes) + ["menuU_arrow"]}
        old = question.layers, question.panes
        question.layers, question.panes = fake, text
        self.addCleanup(lambda: setattr(question, "layers", old[0]))
        self.addCleanup(lambda: setattr(question, "panes", old[1]))
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        for height in arrow_heights:
            state["arrow"] = height
            for _ in range(polls):
                step([screen], None, ctx)
        self.assertEqual(ctx.errors_reported, set())
        return said

    def test_question_then_each_answer_once(self):
        self.assertEqual(self.play(UPPER, LOWER, UPPER),
                         ["Wanna use 10 coins?, No", "Yes", "No"])

    def test_nothing_while_the_arrow_moves(self):
        self.assertEqual(self.play(UPPER, -41.0, LOWER),
                         ["Wanna use 10 coins?, No", "Yes"])


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class TalkChoiceTests(unittest.TestCase):
    def test_the_answers_in_order_once(self):
        from screens import talk_choice
        shown = [("You know it!", "Nope!")] * 5 + [()]
        screen = talk_choice.TalkChoice()
        screen.answers = lambda mem: shown[0]
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append(words))
        ctx = Context(speech, lambda text: None, None)
        while shown:
            step([screen], None, ctx)
            shown.pop(0)
        self.assertEqual(ctx.errors_reported, set())
        self.assertEqual(said, ["You know it!, Nope!"])
