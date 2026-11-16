import unittest
from unittest.mock import patch

from src.card import Card
from src.game import Game


class TestGame(unittest.TestCase):

    def test_add_player(self):
        game = Game()

        game.add_player("Yazan")
        game.add_player("Ahmad")

        self.assertEqual(len(game.players), 2)
        self.assertEqual(game.players[0].name, "Yazan")
        self.assertEqual(game.players[1].name, "Ahmad")

    def test_deal_cards(self):
        game = Game()

        game.add_player("Yazan")
        game.add_player("Ahmad")

        game.deal_cards()

        self.assertEqual(len(game.players[0].hand), 8)
        self.assertEqual(len(game.players[1].hand), 8)
        self.assertEqual(len(game.deck.cards), 40)

    def test_start_discard_pile(self):
        game = Game()

        game.add_player("Yazan")
        game.add_player("Ahmad")
        game.deal_cards()

        game.start_discard_pile()

        self.assertEqual(len(game.discard_pile), 1)
        self.assertIsInstance(game.discard_pile[0], Card)
        self.assertEqual(len(game.deck.cards), 39)

    def test_play_card(self):
        game = Game()

        game.add_player("Yazan")

        player = game.players[0]

        top_card = Card("red", 5)
        playable_card = Card("red", 8)

        game.discard_pile.append(top_card)
        game.active_color = "red"
        player.add_card(playable_card)

        result = game.play_card(player, playable_card)

        self.assertTrue(result)
        self.assertEqual(len(player.hand), 0)
        self.assertEqual(game.discard_pile[-1], playable_card)    

    def test_draw_card_for_player(self):
        game = Game()
        game.add_player("Yazan")
        player = game.players[0]
        cards_before = len(game.deck.cards)
        hand_before = len(player.hand)
        card = game.draw_card_for_player(player)
        self.assertIsInstance(card, Card)
        self.assertEqual(len(game.deck.cards), cards_before - 1)
        self.assertEqual(len(player.hand), hand_before + 1)
        self.assertIn(card, player.hand)

    def test_next_player(self):
        game = Game()
        game.add_player("Yazan")
        game.add_player("Ahmad")
        self.assertEqual(game.get_current_player().name, "Yazan")
        game.next_player()
        self.assertEqual(game.get_current_player().name, "Ahmad")
        game.next_player()
        self.assertEqual(game.get_current_player().name, "Yazan")

    def test_has_winner(self):
        game = Game()
        game.add_player("Yazan")
        game.add_player("Ahmad")
        game.players[0].add_card(Card("red", 5))
        game.players[1].add_card(Card("blue", 8))
        winner = game.has_winner()
        self.assertIsNone(winner)
        game.players[0].hand = []
        winner = game.has_winner()
        self.assertEqual(winner.name, "Yazan")

    def test_refill_deck(self):
        game = Game()
        top_card = Card("red", 5)
        discard_card_1 = Card("blue", 2)
        discard_card_2 = Card("green", 7)
        game.discard_pile = [
            discard_card_1,
            discard_card_2,
            top_card]

        game.deck.cards = []
        game.refill_deck()
        self.assertEqual(len(game.deck.cards), 2)
        self.assertEqual(game.discard_pile, [top_card])
        self.assertCountEqual(
            game.deck.cards,
            [discard_card_1, discard_card_2]
        )
        

    def make_game(self, top_card=None, active_color="red"):
        game = Game()
        for name in ("Yazan", "Ahmad", "Sara", "Omar"):
            game.add_player(name)
        game.discard_pile = [top_card if top_card is not None else Card("red", 5)]
        game.active_color = active_color
        return game

    def test_can_play_card_matches_color_value_or_special_type(self):
        game = self.make_game()
        for card, expected in (
            (Card("red", 8), True),
            (Card("blue", 5), True),
            (Card("blue", 8), False),
            (Card("wild", "color_change"), True),
        ):
            with self.subTest(card=card):
                self.assertEqual(game.can_play_card(card), expected)
        game.discard_pile = [Card("red", "snorer")]
        self.assertTrue(game.can_play_card(Card("blue", "snorer")))

    def test_color_change_requires_active_color_for_following_card(self):
        game = self.make_game(Card("wild", "color_change"), "blue")
        self.assertTrue(game.can_play_card(Card("blue", 8)))
        self.assertFalse(game.can_play_card(Card("red", 8)))
        self.assertTrue(game.can_play_card(Card("wild", "color_change")))

    def test_play_color_change_sets_chosen_color(self):
        game = self.make_game()
        player = game.get_current_player()
        card = Card("wild", "color_change")
        player.add_card(card)
        self.assertTrue(game.play_card(player, card, chosen_color="green"))
        self.assertEqual(game.active_color, "green")
        self.assertEqual(player.hand, [])
        self.assertIs(game.discard_pile[-1], card)

    def test_invalid_chosen_color_leaves_game_unchanged(self):
        game = self.make_game()
        player = game.get_current_player()
        card = Card("wild", "color_change")
        player.add_card(card)
        previous_discard = game.discard_pile.copy()
        self.assertFalse(game.play_card(player, card, chosen_color="purple"))
        self.assertEqual(player.hand, [card])
        self.assertEqual(game.discard_pile, previous_discard)
        self.assertEqual(game.active_color, "red")

    def test_play_color_change_chooses_color_when_unspecified(self):
        game = self.make_game()
        player = game.get_current_player()
        card = Card("wild", "color_change")
        player.add_card(card)
        with patch("src.game.random.choice", return_value="yellow"):
            self.assertTrue(game.play_card(player, card))
        self.assertEqual(game.active_color, "yellow")

    def test_start_discard_pile_uses_number_and_preserves_specials(self):
        game = Game()
        number = Card("green", 7)
        specials = [Card("red", "reverse"), Card("blue", "snorer"),
                    Card("wild", "color_change")]
        game.deck.cards = [number] + specials
        game.start_discard_pile()
        self.assertEqual(game.discard_pile, [number])
        self.assertEqual(game.active_color, "green")
        self.assertCountEqual(game.deck.cards, specials)

    def test_start_discard_pile_without_numbers_fails_without_losing_cards(self):
        for cards in ([], [Card("wild", "color_change")]):
            with self.subTest(cards=cards):
                game = Game()
                game.deck.cards = cards.copy()
                with self.assertRaisesRegex(ValueError, "number card"):
                    game.start_discard_pile()
                self.assertEqual(game.deck.cards, cards)
                self.assertEqual(game.discard_pile, [])
                self.assertIsNone(game.active_color)

    def test_reverse_changes_direction_and_wraps_turn(self):
        game = self.make_game()
        player = game.get_current_player()
        card = Card("red", "reverse")
        player.add_card(card)
        self.assertTrue(game.play_card(player, card))
        self.assertEqual(game.dir, -1)
        game.next_player()
        self.assertEqual(game.current_player_index, 3)
        game.next_player()
        self.assertEqual(game.current_player_index, 2)

    def test_grab_draws_three_for_next_player_in_both_directions(self):
        for direction in (1, -1):
            with self.subTest(direction=direction):
                game = self.make_game()
                game.dir = direction
                player = game.get_current_player()
                target = game.players[direction % len(game.players)]
                card = Card("red", "grab")
                player.add_card(card)
                before = len(game.deck.cards)
                self.assertTrue(game.play_card(player, card))
                self.assertEqual(len(target.hand), 3)
                self.assertEqual(len(game.deck.cards), before - 3)
                game.next_player()
                self.assertIs(game.get_current_player(), target)

    def test_grab_refills_and_handles_insufficient_cards(self):
        game = self.make_game()
        game.deck.cards = []
        grab = Card("red", "grab")
        game.get_current_player().add_card(grab)
        self.assertTrue(game.play_card(game.get_current_player(), grab))
        self.assertEqual(len(game.players[1].hand), 1)
        self.assertEqual(game.discard_pile, [grab])

    def test_grab_must_be_legal(self):
        game = self.make_game()
        grab = Card("blue", "grab")
        game.get_current_player().add_card(grab)
        self.assertFalse(game.play_card(game.get_current_player(), grab))
        self.assertEqual(game.players[1].hand, [])
        game.discard_pile = [Card("red", "grab")]
        self.assertTrue(game.can_play_card(grab))

    def test_snorer_skips_once_in_both_directions(self):
        for direction in (1, -1):
            with self.subTest(direction=direction):
                game = self.make_game()
                game.dir = direction
                game.current_player_index = 3 if direction == 1 else 0
                player = game.get_current_player()
                card = Card("red", "snorer")
                player.add_card(card)
                self.assertTrue(game.play_card(player, card))
                self.assertTrue(game.skip_next)
                expected = (game.current_player_index + 2 * direction) % 4
                game.next_player()
                self.assertEqual(game.current_player_index, expected)
                self.assertFalse(game.skip_next)
                game.next_player()
                self.assertEqual(game.current_player_index, (expected + direction) % 4)

    def test_rejected_card_leaves_hand_and_discard_unchanged(self):
        game = self.make_game()
        player = game.get_current_player()
        card = Card("blue", 8)
        player.add_card(card)
        previous_discard = game.discard_pile.copy()
        self.assertFalse(game.play_card(player, card))
        self.assertEqual(player.hand, [card])
        self.assertEqual(game.discard_pile, previous_discard)
        self.assertEqual(game.active_color, "red")

    def test_take_turn_plays_drawn_card_matching_active_color(self):
        game = self.make_game(Card("wild", "color_change"), "blue")
        player = game.get_current_player()
        unplayable = Card("red", 8)
        drawn = Card("blue", 7)
        player.add_card(unplayable)
        game.deck.cards = [drawn]
        result = game.take_turn()
        self.assertEqual(player.hand, [unplayable])
        self.assertIs(game.discard_pile[-1], drawn)
        self.assertEqual(game.active_color, "blue")
        self.assertEqual(game.current_player_index, 1)
        self.assertIn("played", result)

    def test_take_turn_plays_drawn_color_change(self):
        game = self.make_game()
        player = game.get_current_player()
        unplayable = Card("blue", 8)
        drawn = Card("wild", "color_change")
        player.add_card(unplayable)
        game.deck.cards = [drawn]
        with patch("src.game.random.choice", return_value="green"):
            result = game.take_turn()
        self.assertEqual(player.hand, [unplayable])
        self.assertIs(game.discard_pile[-1], drawn)
        self.assertEqual(game.active_color, "green")
        self.assertIn("played", result)

    def test_take_turn_keeps_unplayable_drawn_card(self):
        game = self.make_game(Card("wild", "color_change"), "blue")
        player = game.get_current_player()
        drawn = Card("red", 8)
        game.deck.cards = [drawn]
        previous_discard = game.discard_pile.copy()
        result = game.take_turn()
        self.assertEqual(player.hand, [drawn])
        self.assertEqual(game.discard_pile, previous_discard)
        self.assertEqual(game.current_player_index, 1)
        self.assertIn("drew", result)

if __name__ == "__main__":
    unittest.main()