"""Offline strategies using the bot's hand and public game state."""
import random

from .player import Player

COLORS = ("red", "blue", "green", "yellow")
DIFFICULTIES = ("Easy", "Medium", "Hard")


class Bot(Player):
    def __init__(self, name, difficulty="Medium"):
        super().__init__(name)
        if difficulty not in DIFFICULTIES:
            raise ValueError(f"Unknown bot difficulty: {difficulty}")
        self.difficulty = difficulty

    def choose_color(self):
        if self.difficulty == "Easy":
            return random.choice(COLORS)
        return max(COLORS, key=lambda color: sum(c.color == color for c in self.hand))

    def choose_card(self, game):
        legal = [card for card in self.hand if game.can_play_card(card)]
        if not legal:
            return None
        if self.difficulty == "Easy":
            return random.choice(legal)
        if self.difficulty == "Hard":
            return self._tactical_move(game, legal)
        return max(legal, key=lambda card: (
            card.value != "color_change",
            card.value in ("snorer", "grab"),
            sum(c.color == card.color for c in self.hand),
        ))

    def _tactical_move(self, game, legal):
        # Compare who would play next and how many follow-up moves we keep.
        def score(card):
            step = {"snorer": 2, "reverse": -1}.get(card.value, 1)
            index = (game.current_player_index + game.dir * step) % len(game.players)
            target = game.players[index]
            count = len(target.hand) + (3 if card.value == "grab" else 0)
            color = self.choose_color() if card.value == "color_change" else card.color
            options = sum(c is not card and (
                c.color == color or c.value in (card.value, "color_change")
            ) for c in self.hand)
            return (
                target is self or count > 2,
                target is self and options > 0,
                card.value != "color_change",
                options,
                min(count, 5),
                isinstance(card.value, int),
            )

        return max(legal, key=score)
