"""LLM-backed opponent with validated moves and an algorithmic fallback."""
from __future__ import annotations

import json
import os
from typing import TYPE_CHECKING
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from .bot import Bot, COLORS
from .card import Card



if TYPE_CHECKING:
    from .game import Game

SYSTEM_PROMPT = """You play Swintus. Pick a legal card index from the supplied list.
Match active color or top value; wild color_change is always legal. Reverse
changes direction, snorer skips the next player, grab makes them draw 3 without
skipping. Save useful wild cards, consider remaining colors and opponent counts.
Return only JSON: {"card_index": integer, "chosen_color": "red|blue|green|yellow"}.
Never invent cards or use information outside the supplied public state and hand.
"""


class AIBot(Bot):
    """Choose moves through Groq Chat Completions, falling back on errors."""

    def __init__(self, name: str) -> None:
        super().__init__(name)
        self.last_error: str | None = None
        self._chosen_color: str | None = None

    def request_move(self, state: dict) -> dict:
        """Send only this bot's hand and public information to the API."""
        key = os.environ.get("GROQ_API_KEY", "").strip()
        if not key:
            raise ValueError("GROQ_API_KEY is not configured")
        model = os.environ.get("GROQ_MODEL", "").strip()
        if not model:
            raise ValueError("GROQ_MODEL is not configured")
        body = json.dumps({
            "model": model,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                         {"role": "user", "content": json.dumps(state)}],
            "response_format": {"type": "json_object"},
        }).encode("utf-8")
        request = Request("https://api.groq.com/openai/v1/chat/completions", data=body,
                          headers={"Authorization": f"Bearer {key}",
                                   "Content-Type": "application/json",
                                   "User-Agent": "Swintus/0.1"})
        with urlopen(request, timeout=20) as response:
            payload = json.load(response)
        return json.loads(payload["choices"][0]["message"]["content"])

    def choose_card(self, game: Game) -> Card | None:
        """Validate the returned index and color before accepting an AI move."""
        self.last_error = None
        self._chosen_color = None
        legal = [i for i, card in enumerate(self.hand) if game.can_play_card(card)]
        if not legal:
            return None
        state = {
            "hand": [{"color": c.color, "value": c.value} for c in self.hand],
            "legal_indices": legal,
            "top_card": {"color": game.discard_pile[-1].color,
                         "value": game.discard_pile[-1].value},
            "active_color": game.active_color,
            "direction": game.dir,
            "current_player_index": game.current_player_index,
            "player_card_counts": [len(p.hand) for p in game.players],
        }
        try:
            move = self.request_move(state)
            index = move["card_index"]
            if type(index) is not int or index not in legal:
                raise ValueError("Invalid card index")
            color = move.get("chosen_color")
            if self.hand[index].value == "color_change" and color not in COLORS:
                raise ValueError("Invalid chosen color")
            self._chosen_color = color if color in COLORS else None
            return self.hand[index]
        except Exception as error:
            # Use fixed messages; never display response bodies or credentials.
            if isinstance(error, HTTPError):
                reason = {
                    400: "Groq rejected the request; check the model and JSON support",
                    401: "Groq API key is invalid",
                    403: "Groq access denied; check account and model permissions",
                    404: "Groq model was not found; check GROQ_MODEL",
                    429: "Groq rate limit or quota reached; wait before retrying",
                }.get(error.code, f"Groq server returned HTTP {error.code}")
            elif isinstance(error, (TimeoutError, URLError)):
                reason = "Cannot reach Groq; check internet access or retry later"
            elif not os.environ.get("GROQ_API_KEY", "").strip():
                reason = "GROQ_API_KEY is missing from configuration"
            elif not os.environ.get("GROQ_MODEL", "").strip():
                reason = "GROQ_MODEL is missing from configuration"
            else:
                reason = "Groq returned an invalid move or response"
            self.last_error = reason + "; algorithmic fallback used."
            return super().choose_card(game)

    def choose_color(self) -> str:
        """Use the model's validated color, or the fallback strategy's color."""
        return self._chosen_color or super().choose_color()
