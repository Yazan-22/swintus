"""Move advice from a player's hand, visible discards and public counts."""
from collections import Counter

from .bot import COLORS
from .deck import Deck


def draw_odds(game):
    """Return playable and total candidates, assuming unseen cards are exchangeable."""
    if not game.deck.cards:
        pool = game.discard_pile[:-1]
    else:
        known = game.discard_pile + game.get_current_player().hand
        total = len(game.deck.cards) + len(game.discard_pile) + sum(len(p.hand) for p in game.players)
        deck = Deck().cards
        copies = total // len(deck)
        visible = Counter((c.color, c.value) for c in known)
        pool = [c for c in deck for _ in range(copies - visible[c.color, c.value])]
    return sum(game.can_play_card(c) for c in pool), len(pool)


def recommend(game):
    player = game.get_current_player()
    hand = player.hand
    legal = [c for c in hand if game.can_play_card(c)]
    if not legal:
        if not game.deck.cards and len(game.discard_pile) == 1:
            return "Click the draw pile to pass. No cards are available."
        return "Draw a card. You have no legal play."

    if len(hand) == 1:
        if hand[0].value == "color_change":
            return "Play Color Change and pick any color to win."
        return f"Play {hand[0]} to win."

    def neighbor(step):
        return game.players[(game.current_player_index + step * game.dir) % len(game.players)]

    def options(card):
        return sum(c is not card and (c.color == card.color or c.value in (card.value, "color_change"))
                   for c in hand)

    target = neighbor(1)
    if len(target.hand) <= 2:
        for value in ("snorer", "grab", "reverse"):
            if value == "reverse" and (neighbor(-1) is target or len(neighbor(-1).hand) <= 2):
                continue
            defense = [c for c in legal if c.value == value]
            if defense:
                choice = max(defense, key=options)
                return (f"Play {choice}. {target.name} has {len(target.hand)} left. "
                        + {"snorer": "Skip their turn.", "grab": "Make them draw up to three.",
                           "reverse": "Send the turn the other way."}[value])
    choice = max(legal, key=lambda c: (c.value != "color_change", options(c)))
    if choice.value == "color_change":
        counts = Counter(c.color for c in hand)
        color = max(COLORS, key=lambda c: counts[c])
        if not counts[color]:
            return "Play Color Change and pick any color. Only wild cards remain."
        return f"Play Color Change and choose {color}. Cards of that color in your hand: {counts[color]}."
    return (f"Play {choice}. If the top card stays the same, "
            f"you will have {options(choice)} playable cards left.")


def hint(game):
    matches, total = draw_odds(game)
    if not total:
        return recommend(game)
    source = "unseen cards" if game.deck.cards else "cards available for reshuffling"
    return (f"{recommend(game)}\n\nEstimated chance of a playable draw: {matches / total:.1%}"
            f"\n{matches} of {total} {source} match the current table.")
