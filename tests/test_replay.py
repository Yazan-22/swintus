from src.card import Card
from src.game import Game
from src.stats import load_history, save_result


def test_public_replay_survives_reload(tmp_path):
    game = Game()
    game.add_player("A")
    game.add_player("B", is_bot=True)
    game.start(record=True)
    first, bot = game.players
    game.current_player_index = 0
    game.active_color = "red"
    game.discard_pile = [Card("red", 5)]
    first.hand = [Card("wild", "color_change"), Card("blue", 4)]
    bot.hand = [Card("yellow", 8)]
    game.deck.cards = [Card("blue", "reverse")]
    assert not game.play_card(first, first.hand[1])
    assert len(game.replay) == 1
    game.play_card(first, first.hand[0], "blue")
    game.next_player()
    game.take_turn()
    game.play_card(first, first.hand[0])
    path = tmp_path / "games"
    save_result(["A", "B"], "A", "PvE", path, replay=game.replay)
    frames = load_history(path)[0]["replay"]
    assert frames == game.replay
    assert frames[1]["color"] == "blue"
    assert frames[2]["action"] == "B drew a card"
    assert frames[2]["counts"] == [1, 2]
    assert frames[3]["direction"] == -1
    assert frames[-1]["counts"] == [0, 1]
    assert "yellow" not in str(frames[1:])


def test_grab_is_one_action_with_updated_counts():
    game = Game()
    game.add_player("A")
    game.add_player("B")
    game.start(record=True)
    actor = game.get_current_player()
    actor.hand = [Card(game.active_color, "grab")]
    game.play_card(actor, actor.hand[0])
    assert len(game.replay) == 2
    assert sorted(game.replay[-1]["counts"]) == [0, 11]
