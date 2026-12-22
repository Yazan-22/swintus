from src.analysis import draw_odds, hint, recommend
from src.card import Card
from src.game import Game


def table():
    game = Game()
    game.add_player("A")
    game.add_player("B")
    game.discard_pile = [Card("red", 5)]
    game.active_color = "red"
    return game


def test_unseen_cards_include_hidden_hands_and_duplicate_decks():
    game = table()
    game.deck.create_deck()
    game.deck.cards = game.deck.cards[3:]
    game.players[0].hand = [Card("blue", 5)]
    game.players[1].hand = [Card("green", 2)]
    # Each set has 13 red cards, three other fives and four wilds.
    assert draw_odds(game) == (38, 110)
    before = hint(game)
    game.players[1].hand[0], game.deck.cards[-1] = game.deck.cards[-1], game.players[1].hand[0]
    assert hint(game) == before
    assert "34.5%" in before


def test_reshuffle_and_pass():
    game = table()
    game.players[0].hand = [Card("blue", 3)]
    game.deck.cards = []
    assert "pass" in hint(game)
    game.discard_pile[:0] = [Card("red", 8), Card("yellow", 1)]
    assert draw_odds(game) == (1, 2)
    assert "Draw a card" in hint(game)


def test_defense_and_wild_advice_leave_state_unchanged():
    game = table()
    game.players[1].hand = [Card("yellow", 8)]
    hand = [Card("red", 2), Card("red", "snorer")]
    game.players[0].hand = hand.copy()
    assert "snorer" in recommend(game)
    assert game.players[0].hand == hand
    game.players[0].hand = [Card("wild", "color_change"), Card("green", 7)]
    assert "choose green" in recommend(game)
    assert game.active_color == "red"
