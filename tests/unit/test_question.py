"""Yes/No questions, talk choices and the sign of a chosen challenge: what is
said, and what waits. Heights from the recording "2026-11-27 yes no up and
down"."""

import os
import sys
import types
import unittest

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod"))
sys.path.insert(0, MOD)
import paths  # noqa: E402

HAVE_GAME = paths.have_game()
if HAVE_GAME:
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
        self.assertEqual(ctx.errors, {})
        return said

    def test_question_then_each_answer_once(self):
        self.assertEqual(self.play(UPPER, LOWER, UPPER),
                         ["Wanna use 10 coins?, No", "Yes", "No"])

    def test_nothing_while_the_arrow_moves(self):
        self.assertEqual(self.play(UPPER, -41.0, LOWER),
                         ["Wanna use 10 coins?, No", "Yes"])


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
                         [("I'll do it!, Not right now...", False), ("Not right now...", True),
                          ("I'll do it!", True)])

    def test_not_on_the_first_answer_says_where_it_is(self):
        answers = ("I'll do it!", "Not right now...")
        self.assertEqual(self.play([(answers, "Not right now...")] * 5),
                         [("I'll do it!, Not right now..., Not right now...", False)])


@unittest.skipUnless(HAVE_GAME, "needs the game file")
class ChallengeSignTests(unittest.TestCase):
    def test_only_new_words_and_they_wait(self):
        from screens import challenge_list
        screen = challenge_list.ChallengeList()
        screen.layouts = types.SimpleNamespace(visible=lambda mem, where, pane: True)
        screen.said = {"T_c_stage_02": "Sweet Challenge"}
        words = {"T_signboard": "Sweet Challenge", "T_goal": "Clear three games!"}
        self.addCleanup(setattr, challenge_list, "panes", challenge_list.panes)
        challenge_list.panes = types.SimpleNamespace(TEXT_BOX=1, text=lambda mem, pane: words[pane])
        mem = types.SimpleNamespace(u32=lambda at: 1)
        said = []
        speech = types.SimpleNamespace(say=lambda words, interrupt=True: said.append((words, interrupt)))
        ctx = Context(speech, lambda text: None, None)
        for _ in range(8):
            screen.sign(mem, ctx, 0x100, {name: name for name in words})
        self.assertEqual(said, [("Clear three games!", False)])
