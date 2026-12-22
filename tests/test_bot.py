import unittest
from unittest.mock import patch
from src.bot import Bot
from src.card import Card
from src.game import Game


class TestBot(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.game.add_player("Bot", is_bot=True)
        self.game.add_player("Human")
        self.bot = self.game.players[0]
        self.game.players[1].add_card(Card("green", 2))
        self.game.discard_pile = [Card("red", 5)]
        self.game.active_color = "red"

    @patch("src.bot.random.choice", side_effect=lambda choices: choices[-1])
    def test_easy_randomizes_only_legal_moves(self, choice):
        bot = Bot("Easy", "Easy")
        bot.hand = [Card("red", 1), Card("blue", 5), Card("green", 3)]
        self.assertIs(bot.choose_card(self.game), bot.hand[1])
        choice.assert_called_once_with(bot.hand[:2])
        self.assertEqual(bot.choose_color(), "yellow")

    def test_hard_reverses_away_from_near_winner(self):
        self.game.add_player("Other")
        self.game.players[2].hand = [Card("green", i) for i in range(5)]
        number, reverse = Card("red", 1), Card("red", "reverse")
        self.bot.hand = [number, reverse]
        self.assertIs(self.bot.choose_card(self.game), number)
        self.bot.difficulty = "Hard"
        self.assertIs(self.bot.choose_card(self.game), reverse)
        self.game.dir = -1
        self.assertIs(self.bot.choose_card(self.game), number)

    def test_hard_sets_up_an_extra_turn(self):
        self.bot.difficulty = "Hard"
        grab, skip = Card("red", "grab"), Card("red", "snorer")
        self.bot.hand = [grab, skip]
        self.game.take_turn()
        self.assertIs(self.game.get_current_player(), self.bot)
        self.assertEqual(self.bot.hand, [grab])

    def test_saves_wild_and_prefers_common_color(self):
        red = Card("red", 7)
        self.bot.hand = [Card("wild", "color_change"), Card("blue", 5), red, Card("red", 9)]
        self.assertIs(self.bot.choose_card(self.game), red)

    def test_snorer_priority(self):
        snorer = Card("red", "snorer")
        self.bot.hand = [Card("red", 7), snorer]
        self.assertIs(self.bot.choose_card(self.game), snorer)

    def test_wild_selects_most_common_color(self):
        wild = Card("wild", "color_change")
        self.bot.hand = [wild, Card("blue", 8), Card("blue", 9)]
        self.game.take_turn()
        self.assertIs(self.game.discard_pile[-1], wild)
        self.assertEqual(self.game.active_color, "blue")

    def test_draw_and_play(self):
        drawn = Card("red", 9)
        self.bot.hand = [Card("blue", 8)]
        self.game.deck.cards = [drawn]
        self.game.take_turn()
        self.assertIs(self.game.discard_pile[-1], drawn)
        self.assertEqual(self.game.current_player_index, 1)

    def test_no_legal_move(self):
        self.bot.hand = [Card("blue", 8)]
        self.assertIsNone(self.bot.choose_card(self.game))

    def test_empty_draw_pile_passes(self):
        self.bot.hand = [Card("blue", 8)]
        self.game.deck.cards = []
        self.assertIn("passed", self.game.take_turn())
        self.assertEqual(self.game.current_player_index, 1)
