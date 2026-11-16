"""Offline tests for AI validation, transport, and game integration."""
import io
import json
import unittest
from unittest.mock import patch

from src.ai_bot import AIBot
from src.card import Card
from src.game import Game


class TestAIBot(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.game.add_player("AI", is_ai=True)
        self.game.add_player("Human")
        self.bot = self.game.players[0]
        self.game.discard_pile = [Card("red", 5)]
        self.game.active_color = "red"
        self.bot.hand = [Card("red", 2), Card("blue", 8), Card("wild", "color_change")]

    def test_valid_move_and_color(self):
        with patch.object(self.bot, "request_move", return_value={"card_index": 2, "chosen_color": "blue"}):
            self.assertIs(self.bot.choose_card(self.game), self.bot.hand[2])
        self.assertEqual(self.bot.choose_color(), "blue")
        self.assertIsNone(self.bot.last_error)

    def test_invalid_responses_and_network_errors_fall_back(self):
        for response in ({"card_index": 1}, {"card_index": -1}, {"card_index": True},
                         {"card_index": 2, "chosen_color": "purple"}, {}, None):
            with self.subTest(response=response):
                with patch.object(self.bot, "request_move", return_value=response):
                    self.assertIs(self.bot.choose_card(self.game), self.bot.hand[0])
                self.assertIsNotNone(self.bot.last_error)
        with patch.object(self.bot, "request_move", side_effect=TimeoutError):
            self.assertIs(self.bot.choose_card(self.game), self.bot.hand[0])
        self.assertIsNotNone(self.bot.last_error)

    def test_no_legal_moves_does_not_call_api(self):
        self.bot.hand = [Card("blue", 8)]
        with patch.object(self.bot, "request_move") as request:
            self.assertIsNone(self.bot.choose_card(self.game))
            request.assert_not_called()

    def test_state_does_not_expose_opponent_hand(self):
        self.game.players[1].hand = [Card("yellow", 9)]
        with patch.object(self.bot, "request_move", return_value={"card_index": 0}) as request:
            self.bot.choose_card(self.game)
        state = request.call_args.args[0]
        self.assertEqual(state["player_card_counts"], [3, 1])
        self.assertNotIn("yellow", json.dumps(state["hand"]))
        self.assertNotIn("players", state)

    def test_http_request_and_response(self):
        payload = {"choices": [{"message": {"content": '{"card_index": 0}'}}]}
        with patch.dict("os.environ", {"GROQ_API_KEY": "test-key", "GROQ_MODEL": "test-model"}):
            with patch("src.ai_bot.urlopen", return_value=io.BytesIO(json.dumps(payload).encode())) as transport:
                self.assertEqual(self.bot.request_move({"legal_indices": [0]}), {"card_index": 0})
        request = transport.call_args.args[0]
        self.assertEqual(request.full_url, "https://api.groq.com/openai/v1/chat/completions")
        self.assertEqual(request.get_header("User-agent"), "Swintus/0.1")
        self.assertEqual(json.loads(request.data)["model"], "test-model")
        self.assertEqual(transport.call_args.kwargs["timeout"], 20)

    def test_ai_turn_uses_selected_wild_color(self):
        with patch.object(self.bot, "request_move", return_value={"card_index": 2, "chosen_color": "green"}):
            self.game.take_turn()
        self.assertEqual(self.game.active_color, "green")
        self.assertEqual(self.game.current_player_index, 1)

    def test_missing_credentials_fall_back(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertIs(self.bot.choose_card(self.game), self.bot.hand[0])
        self.assertIsNotNone(self.bot.last_error)
