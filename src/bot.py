"""Deterministic strategy using only the bot's own hand and legal moves."""
from .player import Player

COLORS = ("red", "blue", "green", "yellow")


class Bot(Player):
    def choose_color(self):
        return max(COLORS, key=lambda color: sum(c.color == color for c in self.hand))

    def choose_card(self, game):
        legal = [card for card in self.hand if game.can_play_card(card)]
        if not legal:
            return None
        return max(legal, key=lambda card: (
            card.value != "color_change",
            card.value in ("snorer", "grab"),
            sum(c.color == card.color for c in self.hand),
        ))
