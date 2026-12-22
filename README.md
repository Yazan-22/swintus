# Swintus

---

## Objective

The main objective is:

> **Be the first player to get rid of all the cards in your hand.**

Players take turns placing cards that match the card currently on top of the discard pile.

You can usually play a card if it matches:

*  The **color**
*  The **number**
*  The requirements of a **special card**

The game becomes more chaotic when special cards are played.

---

##  Number of Players

Swintus can be played by:

**2–10 players**


---

##  Setup

### 1. Shuffle the cards

Shuffle the entire deck.

### 2. Deal the cards

Each player receives:

> **8 cards**

Players keep their cards hidden from everyone else.

### 3. Create the draw pile

Place the remaining cards face-down in the center of the table.

This is the **draw pile**.

### 4. Start the discard pile

Take the top card from the draw pile and place it face-up next to it.

This becomes the **discard pile**.

The player whose turn it is now starts the game.

---

#  How to Play

Players take turns clockwise unless a card changes the direction.

On your turn, look at the top card of the discard pile.

You may play a card that matches the current card by:

###  Matching the color

For example:

```text
Top card: 🔴 5

You can play:
🔴 2
🔴 7
🔴 9
```

###  Matching the number

For example:

```text
Top card: 🔴 5

You can play:
🔵 5
🟢 5
🟡 5
```

So the basic rule is:

> **Same color OR same number.**

---

##  What if You Cannot Play?

If you don't have a playable card:

1. Draw one card from the draw pile.
2. If the drawn card can be played, you may play it according to the rules.
3. Otherwise, your turn ends.

---

#  Special Cards

Special cards are what make Swintus different from a simple matching game.

Different editions of Swintus may contain slightly different cards or rules, so always check the rule sheet included with your particular edition.

The following are common special cards.

---

##  "Grab" 

**Effect:**

The next player must draw **3 cards**.

Example:

```text
You → play Grab

Next player:
⬇️
Draws 3 cards
```

This is one of the main attack cards in the game.

---

##  "Snorer"

**Effect:**

The next player **loses their turn**.

Example:

```text
You
 ↓
Play Snorer
 ↓
Next player ❌
 ↓
Following player 
```

---

## "Reverse"

**Effect:**

The direction of play is reversed.

Before:

```text
Alice → Bob → Carol → David
```

After Reverse:

```text
Alice ← Bob ← Carol ← David
```

---

#  "Color Change"

The **Color Change** allows the player to choose the color that must be played next.

For example:

```text
Current card: 🔴 4

You play:
 Color Change

You choose:
🔵 BLUE
```

The next player must now play a blue card or another card that is legally playable.

This card is particularly useful when you have many cards of one color.

---

#  "Reaction Card"

Some versions include **Reaction Card**

When it is played, players must quickly react by placing their hand on the deck/table.

The last player to react receives a penalty according to the rules of the edition being played.

This turns the game into a quick reaction challenge:

>  **PLAY → REACT → PANIC → LAST PLAYER GETS PENALTY** 

---

#   "Silence"

**Silence** is a special card that introduces a temporary silence rule.

After it is played, the affected player must remain silent for the specified period according to the rules.

Speaking when you are not allowed to can result in a penalty.

---

# "Interception"

Some editions/rules also allow **Interception**.

If another player plays a card and you have an identical card, you may be able to play it immediately, even when it is not your turn.

Example:

```text
Top card:
🔴 5

Player A's turn

Player B has:
🔴 5

Player B:
 INTERCEPT!
🔴 5
```

Player B effectively takes control of the play.


---

#  The "Swintus!" Rule

One of the most important rules is calling:

> **"Swintus!"**

When you are down to **two cards**, you need to announce "Swintus!" according to the rules.

For example:

```text
Your hand:

🔴 7
🟢 3

You are about to play 🔴 7.

Before doing so:

 "Swintus!"
```

If you forget to announce it and another player catches you, you may receive a penalty, commonly **drawing 3 cards**.

---

#  Winning the Round

The first player who gets rid of **all cards in their hand** wins the round.

Example:

```text
Your hand:

🟢 2
```

You play:

```text
🟢 2
```

Your hand is now empty.

 **You win the round!**

---

#  Scoring


In the common scoring approach, the winner receives points based on the cards remaining in the other players' hands.

For example:

```text
Player A → 0 cards
Player B → 4 cards
Player C → 6 cards
Player D → 3 cards
```

The winner can receive points based on the value of the cards remaining in the other players' hands.



---
---
# Current Implementation

- Tkinter GUI with local PvP, algorithmic PvE, and LLM-powered PvAI modes.
- 56-card deck: 40 numbers, four each of Reverse, Snorer, Grab, and Color Change.
- Eight cards per player; opening discard is always a number.
- Grab draws up to three available cards for the next player without skipping.
- Automatic bot turns, hidden bot hands, private draws, and a chosen-color indicator.
- Replay prompt starts a fresh round with the same players and mode.
- API move validation, 20-second network timeout, background calls, and visible
  algorithmic fallback on API errors or invalid responses.
- Interception, reaction/silence cards, scoring, and Swintus announcements are not implemented.

# How to Run

Use Python 3.14 with Tkinter installed. From the project root:

```powershell
python -m src.main
```

Select Local players (PvP), Algorithmic bot (PvE), or AI opponent (PvAI).
The first player is human in either bot mode; all remaining players are opponents.

Selecting a difficulty switches to Algorithmic bot and applies to all opponents.
These levels work offline.

- **Easy** picks a random legal move and wild color.
- **Medium** (default) saves wilds, favors skips and grabs, and prefers common colors.
- **Hard** considers turn direction and opponent hand sizes, tries to keep players
  with one or two cards from winning, and plans follow-up moves.

Open **Statistics** on the setup screen for a history of completed games.
Select a player to see wins, losses, a win/loss bar and a cumulative win-rate graph.
Results are grouped by exact player name across modes, including bots. Use distinct
names to track different opponents. History stays on this computer in
`~/.swintus/history.jsonl`. Leaving a round early does not count.

To watch a completed round, open **Statistics**, select a game and click
**Replay selected game**. Use Previous and Next to step through moves or
Play and Pause to watch at 0.5x to 4x speed. Play at the end starts over.
Each new result includes the public discard, active color, direction, deck
size and hand counts after each action. Drawn cards stay private. Older
results still count toward statistics and have no replay.

On a human turn, click **Hint** to get a suggested play and an explanation.
The advisor considers legal moves, follow-up options and opponents close to
winning. Draw odds assume all unseen cards are equally likely, including
cards held by opponents. The estimate uses the deck composition, visible
discards and your hand. When the pile is empty, the calculation uses only
cards that will be reshuffled. Hints never play a card for you.

Choose **Tutorial** on the setup screen for a seven-step practice round.
Click cards, draw, skip the coach and choose a wild color. You can retry
mistakes, restart or return to setup at any time. Practice never affects statistics.

Use **Motion** and **Sound** on the setup screen to turn effects on or off
for this session. You can also mute sound during a round. Cards slide into
your hand and onto the discard pile. The table shows direction, draw pile size,
bot levels and last-card warnings. Windows plays five locally generated cues
for deals, draws, regular plays, special cards and wins. Other platforms use
the Tk system bell.
Install the configuration dependency with `python -m pip install python-dotenv`.
HTTPS requests use the standard library urllib module.

## AI opponent setup

Set these in the same PowerShell terminal before launching:

```powershell
$env:GROQ_API_KEY = "your-api-key"
$env:GROQ_MODEL = "your-groq-model-id"
python -m src.main
```

Use an API model available to your account that supports Chat Completions and
JSON object responses. A Groq account with available quota and an internet connection are needed.
Keys are read from environment variables; never put them into source files or
commit them. The app loads `.env` from the project root at startup. Values in that file override
existing terminal variables. You can put `GROQ_API_KEY=...` and `GROQ_MODEL=...`
on separate lines in that file.

The AI receives its own hand, legal card indices, the top card, active color,
turn direction, and public player card counts. It does not receive opponents'
hands. It returns a card index and chosen color as JSON. All moves are validated
locally. If a request fails or is invalid, the status message explicitly says
that the algorithmic fallback was used. A fallback is not a successful LLM demo.

## Testing and demo checklist

[Game checks](https://github.com/Yazan-22/swintus/actions/workflows/tests.yml)
runs Ruff and pytest on Windows with Python 3.14 for pushes and pull requests.

```powershell
python -m pip install --group test
python -m ruff check --select E9,F63,F7,F82 src tests
python -m pytest
```

With pip older than 25.1, install the tools with `python -m pip install pytest pytest-cov ruff`.
Pytest runs the existing unittest suite and the headless GUI tests. It reports
statement coverage for all of `src` and fails below 50%. For a line-by-line
report run `python -m coverage html` after testing and open `htmlcov/index.html`.
The GUI tests replace Tk widgets and dialogs, so check the layout manually.

Offline API tests use mocked responses and do not spend API credits.
Before submission, run on Python 3.14, launch the GUI, select PvAI, and confirm
an AI turn completes without the fallback warning. Also check PvP, PvE, wild
color selection, and the replay prompt. Live API access must be verified locally
with your own credentials; passing offline tests does not establish connectivity.

---
#  Game Flow

The complete game loop is:

```text
        ┌─────────────────┐
        │  Deal 8 cards   │
        └────────┬────────┘
                 ↓
        ┌─────────────────┐
        │ Reveal a card   │
        └────────┬────────┘
                 ↓
        ┌─────────────────┐
        │  Your turn      │
        └────────┬────────┘
                 ↓
       ┌───────────────────┐
       │ Can you play?     │
       └───────┬─────┬─────┘
               │YES  │NO
               ↓     ↓
           Play card  Draw
               │     │
               └──┬──┘
                  ↓
          ┌───────────────┐
          │ Special card?│
          └───────┬───────┘
                  ↓
           Apply its effect
                  ↓
          Next player's turn
                  ↓
          ┌───────────────┐
          │  No cards?    │
          └───────┬───────┘
                  │
              YES ↓
              WIN!
```

---

Groq API endpoint: https://api.groq.com/openai/v1/chat/completions.
Choose a model available in your Groq console that supports JSON object responses.
