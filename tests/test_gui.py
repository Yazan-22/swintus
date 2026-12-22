"""Exercise the actual GUI event handlers with no desktop or network access."""
from unittest.mock import MagicMock, Mock

import pytest

from src import gui
from src.card import Card


class Variable:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = value


@pytest.fixture
def app(monkeypatch):
    widgets = MagicMock()
    widgets.StringVar = widgets.BooleanVar = Variable
    widgets.Frame.return_value.winfo_width.return_value = 1000
    root = Mock()
    root.winfo_screenwidth.return_value = 1200
    root.winfo_screenheight.return_value = 900
    monkeypatch.setattr(gui, "tk", widgets)
    monkeypatch.setattr(gui, "PlayingCard", Mock())
    monkeypatch.setattr(gui, "messagebox", Mock())
    gui.messagebox.askyesno.return_value = False
    monkeypatch.setattr(gui, "save_result", Mock())
    monkeypatch.setattr(gui, "play_sound", Mock())
    monkeypatch.setattr(gui.SwintusGUI, "_clear_screen", lambda self: setattr(self, "screen", Mock()))
    return gui.SwintusGUI(root)


@pytest.mark.parametrize("name", ["  ", " player 1 "])
def test_invalid_names_keep_setup_open(app, name):
    app.player_vars[1].set(name)
    app._start_game()
    assert app.game is None
    gui.messagebox.showwarning.assert_called_once()


def test_bot_setup_applies_level_to_all_opponents(app):
    app._add_player()
    app.mode.set("PvE")
    app.difficulty.set("Hard")
    app.sound_on.set(False)
    app._start_game()
    human, *bots = app.game.players
    assert not isinstance(human, gui.Bot)
    assert [bot.difficulty for bot in bots] == ["Hard", "Hard"]
    assert all(len(player.hand) == 8 for player in app.game.players)
    gui.play_sound.assert_not_called()


def test_draw_play_and_record_win_once(app):
    app._start_game()
    game = app.game
    game.current_player_index = 0
    first, second = game.players
    first.hand = [Card("green", 2)]
    second.hand = [Card("blue", 7)]
    game.active_color = "red"
    game.discard_pile = [Card("red", 5)]
    drawn = Card("red", 7)
    game.deck.cards = [drawn]
    app.refresh_gui()
    app.draw_card()
    assert game.get_current_player() is first
    assert first.hand[-1] is drawn
    gui.play_sound.assert_called_with(app.root, "draw")
    app.play_card(drawn)
    assert game.get_current_player() is second
    app.play_card(second.hand[0])
    assert app.game_over
    gui.play_sound.assert_called_with(app.root, "win")
    app._finish_game(second)
    gui.save_result.assert_called_once_with(["Player 1", "Player 2"], "Player 2", "PvP",
                                            replay=game.replay)
    assert game.replay[-1]["counts"] == [1, 0]


def test_cancel_wild_preserves_hand_and_turn(app, monkeypatch):
    app._start_game()
    player = app.game.get_current_player()
    wild = Card("wild", "color_change")
    player.hand = [wild]
    monkeypatch.setattr(app, "_choose_color", lambda: None)
    app.play_card(wild)
    assert player.hand == [wild]
    assert app.game.get_current_player() is player
    gui.save_result.assert_not_called()


def test_hint_only_on_human_turns(app):
    app.mode.set("PvE")
    app._start_game()
    app.game.current_player_index = 1
    app._show_hint()
    gui.messagebox.showinfo.assert_not_called()
    app.game.current_player_index = 0
    app._show_hint()
    assert "playable draw" in gui.messagebox.showinfo.call_args.args[1]
