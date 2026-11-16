import unittest

from src.card import Card
from src.deck import Deck


class TestDeck(unittest.TestCase):

    def test_deck_has_56_cards(self):
        deck = Deck()

        self.assertEqual(len(deck.cards), 56)

    def test_deck_composition(self):
        deck = Deck()
        for color in ("red", "blue", "green", "yellow"):
            with self.subTest(color=color):
                self.assertCountEqual(
                    [card.value for card in deck.cards if card.color == color],
                    list(range(10)) + ["reverse", "snorer", "grab"],
                )
        wild_cards = [card for card in deck.cards if card.color == "wild"]
        self.assertEqual(len(wild_cards), 4)
        self.assertTrue(all(card.value == "color_change" for card in wild_cards))

    def test_shuffle_keeps_same_number_of_cards(self):
        deck = Deck()

        original_cards = deck.cards.copy()
        deck.shuffle()

        self.assertEqual(len(deck.cards), 56)
        self.assertCountEqual(deck.cards, original_cards)

    def test_draw_card(self):
        deck = Deck()

        card = deck.draw_card()

        self.assertIsInstance(card, Card)
        self.assertEqual(len(deck.cards), 55)


if __name__ == "__main__":
    unittest.main()