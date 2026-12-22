import unittest

from src.tutorial import Tutorial


class TestTutorial(unittest.TestCase):
    def test_practice_round_and_retries(self):
        lesson = Tutorial()
        hand = lesson.player.hand
        self.assertTrue(lesson.act())
        self.assertTrue(lesson.act(hand[0]))
        self.assertEqual(lesson.step, 0)
        self.assertIsNone(lesson.act(hand[1]))
        self.assertIsNone(lesson.act(hand[1]))
        self.assertIsNone(lesson.act())
        self.assertIsNone(lesson.act(hand[-1]))
        self.assertEqual(lesson.game.discard_pile[-1].value, "snorer")
        self.assertIs(lesson.game.get_current_player(), lesson.player)
        self.assertIsNone(lesson.act())
        self.assertTrue(lesson.act(hand[-1], "blue"))
        self.assertEqual(lesson.step, 5)
        self.assertIsNone(lesson.act(hand[-1], "green"))
        self.assertEqual(lesson.game.discard_pile[-1].value, 6)
        self.assertIsNone(lesson.act(hand[0]))
        self.assertTrue(lesson.complete)
        self.assertEqual(lesson.step, len(lesson.hints))
