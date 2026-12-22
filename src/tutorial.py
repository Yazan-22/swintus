"""A scripted two-player practice round using normal card rules."""
from .game import Game
from .card import Card


class Tutorial:
    hints = (
        "Empty your hand to win. Match the top card's color by playing red 7.",
        "Your opponent played red 3. Match the number with blue 3 to switch colors.",
        "Your opponent played blue 4. Nothing matches, so draw one card.",
        "Play the blue Snorer you just drew. It skips the next player.",
        "You get another turn! Green 2 doesn't match the blue Snorer. Draw again.",
        "Color Change works on any card. Play it and pick green for your last card.",
        "Your opponent followed with green 6. Play your last card to win!",
    )

    def __init__(self):
        self.step = 0
        self.game = game = Game()
        game.add_player("You")
        game.add_player("Coach")
        self.player, coach = game.players
        self.player.hand = [Card("green", 2), Card("red", 7), Card("blue", 3)]
        coach.hand = [Card("red", 3), Card("blue", 4), Card("green", 6), Card("yellow", 9)]
        game.deck.cards = [Card("wild", "color_change"), Card("blue", "snorer")]
        game.discard_pile = [Card("red", 5)]
        game.active_color = "red"

    @property
    def complete(self):
        return self.game.has_winner() is self.player

    def act(self, card=None, color=None):
        """Draw or play, returning a hint on mistakes without advancing."""
        game = self.game
        if self.complete:
            return "Practice complete."
        if card is None:
            if any(game.can_play_card(c) for c in self.player.hand):
                return "You have a matching card. Play it before drawing."
            game.draw_card_for_player(self.player)
        else:
            if card.value == "color_change" and color != "green":
                return "Any color is legal. Pick green here to set up your last move."
            if card not in self.player.hand or not game.play_card(self.player, card, color):
                return "Try again. Match the active color or the top card's value."
            if not self.complete:
                game.next_player()
                if game.get_current_player() is not self.player:
                    game.take_turn()
        self.step += 1
