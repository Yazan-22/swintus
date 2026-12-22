from .deck import Deck
from .player import Player
from .bot import Bot
from .ai_bot import AIBot
import random

COLORS  =("red", "blue", "green", "yellow")

class Game:
    def __init__(self):
        self.deck = Deck()
        self.players: list[Player] = []
        self.dir = 1 # moves right to get next player
        self.current_player_index = 0
        self.discard_pile = []
        self.skip_next = False
        self.active_color = None
        self.replay = []
        self.recording = False

    def _record(self, action):
        if not self.recording:
            return
        top = self.discard_pile[-1]
        self.replay.append(dict(action=action, top=[top.color, top.value],
                                color=self.active_color, direction=self.dir,
                                deck=len(self.deck.cards),
                                counts=[len(p.hand) for p in self.players]))
    
    def _reverse_players_order(self):
        self.dir *= -1 # reverse the direction to get next player
        

    def get_current_player(self) -> Player:
        return self.players[self.current_player_index]    
    
    def next_player(self):
        # next_player_index = self.current_player_index + self.dir
        # if next_player_index == -1:
        #     next_player_index = len(self.players) - 1
        # if next_player_index == len(self.players):
        #     next_player_index = 0
        # self.current_player_index = next_player_index
        steps = 2 if self.skip_next else 1
        self.current_player_index = (
        self.current_player_index + self.dir * steps
        ) % len(self.players)

        self.skip_next = False

    def add_player(self, name, is_bot=False, is_ai=False, difficulty="Medium"):
        player = AIBot(name) if is_ai else Bot(name, difficulty) if is_bot else Player(name)
        self.players.append(player)

    def deal_cards(self, cards_per_player=8):
        self.deck.shuffle()

        for player in self.players:
            for _ in range(cards_per_player):
                card = self.deck.draw_card()
                player.add_card(card)

    def start_discard_pile(self):
        for index in range(len(self.deck.cards) - 1, -1, -1):
            if isinstance(self.deck.cards[index].value, int):
                card = self.deck.cards.pop(index)
                self.discard_pile.append(card)
                self.active_color = card.color
                return
        raise ValueError("Cannot start the discard pile without a number card.")
    
    def refill_deck(self):
        top_card = self.discard_pile[-1]
        cards_to_shuffle = self.discard_pile[:-1]
        self.deck.cards = cards_to_shuffle
        self.discard_pile = [top_card]
        self.deck.shuffle()

    def play_card(self, player, card, chosen_color=None):
        if not self.can_play_card(card):
            return False

        # Decide the color before removing the card
        if card.value == "color_change":
            if chosen_color is None:
                chosen_color = random.choice(COLORS)

            if chosen_color not in COLORS:
                return False

        played_card = player.play_card(card)
        self.discard_pile.append(played_card)

        # Update the active color
        if played_card.value == "color_change":
            self.active_color = chosen_color
        else:
            self.active_color = played_card.color

        # Special card effects
        action = f"{player.name} played {played_card}"
        if played_card.value == "reverse":
            self._reverse_players_order()
            action += " and reversed the direction"

        elif played_card.value == "snorer":
            self.skip_next = True
            action += f" and skipped {self.players[(self.current_player_index + self.dir) % len(self.players)].name}"

        elif played_card.value == "grab":
            target_index = (self.current_player_index + self.dir) % len(self.players)
            target = self.players[target_index]
            before = len(target.hand)
            for _ in range(3):
                if not self.deck.cards and len(self.discard_pile) <= 1:
                    break
                self.draw_card_for_player(target, penalty=True)
            action += f". {target.name} drew {len(target.hand) - before}"

        self._record(action)
        return True
    
    def draw_card_for_player(self, player:Player, *, penalty=False):
        if not self.deck.cards:
            self.refill_deck()      
        if not self.deck.cards:
            self._record(f"{player.name} passed with no cards to draw")
        card = self.deck.draw_card()
        player.add_card(card)
        if not penalty:
            self._record(f"{player.name} drew a card")
        return card
    
    def take_turn(self):
        player = self.get_current_player()
        def choose_card():
            if isinstance(player, Bot):
                return player.choose_card(self)
            return next((c for c in player.hand if self.can_play_card(c)), None)

        card = choose_card()
        if card is None:
            try:
                drawn = self.draw_card_for_player(player)
            except ValueError:
                result = f"{player.name} passed (no cards to draw)"
            else:
                result = f"{player.name} drew a card"
                card = choose_card()
        if card is not None:
            chosen_color = player.choose_color() if isinstance(player, Bot) else None
            self.play_card(player, card, chosen_color=chosen_color)
            result = f"{player.name} played {card}"
        self.next_player()
        return result
    
    def has_winner(self):
        for player in self.players:
            if len(player.hand) == 0:
                return player

        return None
    
    def start(self, *, record=False):
        self.deal_cards()
        self.start_discard_pile()
        self.current_player_index = random.randrange(len(self.players))
        self.recording = record
        self.replay.clear()
        self._record(f"{self.get_current_player().name} starts")

    def play_game(self):
        while self.has_winner() is None:
            result = self.take_turn()
            print(result)

        winner = self.has_winner()
        print(f"Winner: {winner.name}")    

    def can_play_card(self, card):
        top_card = self.discard_pile[-1]

        # Color Change can always be played
        if card.value == "color_change":
            return True

        # Match the active color
        if card.color == self.active_color:
            return True

        # Match the number or special-card type,
        # unless the top card is Color Change
        if top_card.value != "color_change":
            return card.value == top_card.value

        return False        
