import unittest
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
