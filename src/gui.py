import tkinter as tk
import os
import queue
import threading
from tkinter import messagebox, ttk
from .stats import load_history, save_result, player_trend
from .tutorial import Tutorial
from .sound import play_sound
from .card import Card
from .analysis import hint

from .game import Game
from .bot import Bot, DIFFICULTIES
from .ai_bot import AIBot

DEFAULT_PLAYERS = ["Player 1", "Player 2"]
MAX_PLAYERS = 10
CARDS_PER_PLAYER = 8

# Color palette
BG = "#0C1B19"
PANEL = "#142E28"
PANEL_LIGHT = "#203D34"
BORDER = "#355549"
TEXT = "#F7F9FF"
MUTED = "#A9BEB0"
GOLD = "#F8BE60"
GREEN = "#7CE7A5"

CARD_COLORS = {
    "red": "#D64F62",
    "blue": "#477ADB",
    "green": "#2A9F7C",
    "yellow": "#EEC65A",
}



class PlayingCard(tk.Canvas):
    """Vector card artwork, sized in pixels so long labels never clip."""
    def __init__(self, parent, card=None, command=None, large=False, playable=False):
        self.w, self.h = (150, 204) if large else (100, 140)
        super().__init__(parent, width=self.w + 10, height=self.h + 10,
                         bg=parent.cget("bg"), highlightthickness=0,
                         takefocus=bool(command), cursor="hand2" if command else "")
        self.command = command
        self.motion = None
        self.bind("<Destroy>", self._stop_motion)
        self.paint(card, playable=playable)
        self.bind("<Button-1>", self.activate)
        self.bind("<Return>", self.activate)
        self.bind("<space>", self.activate)
        self.bind("<Enter>", lambda event: self.itemconfigure("edge", outline=GOLD))
        self.bind("<Leave>", lambda event: self.itemconfigure("edge", outline=self.edge))
        self.bind("<FocusIn>", lambda event: self.itemconfigure("edge", outline=GOLD))
        self.bind("<FocusOut>", lambda event: self.itemconfigure("edge", outline=self.edge))

    def _stop_motion(self, event=None):
        if self.motion is not None:
            self.after_cancel(self.motion)
            self.motion = None

    def slide_in(self, dx, dy, delay=0):
        """Ease the artwork into place without changing the layout or hit area."""
        self._stop_motion()
        self.move("all", dx, dy)

        def frame(step, previous=1):
            remaining = (1 - step / 10) ** 3
            self.move("all", dx * (remaining - previous), dy * (remaining - previous))
            self.motion = self.after(16, frame, step + 1, remaining) if step < 10 else None

        self.motion = self.after(delay, frame, 1)

    def activate(self, event=None):
        if self.command:
            self.command()

    def rounded(self, x1, y1, x2, y2, radius=12, **options):
        points = [x1+radius,y1,x2-radius,y1,x2,y1,x2,y1+radius,
                  x2,y2-radius,x2,y2,x2-radius,y2,x1+radius,y2,
                  x1,y2,x1,y2-radius,x1,y1+radius,x1,y1]
        return self.create_polygon(points, smooth=True, splinesteps=24, **options)

    def paint(self, card=None, active_color=None, playable=False):
        self._stop_motion()
        self.delete("all")
        w, h = self.w, self.h
        self.edge = GOLD if playable else "#E5E4DA"
        self.rounded(8, 9, w+7, h+7, fill="#071510", outline="")
        self.rounded(3, 3, w+2, h+2, fill="#FAF8EF", outline=self.edge, width=3, tags="edge")
        color = CARD_COLORS.get(card.color, "#243746") if card else "#243746"
        self.rounded(9, 9, w-4, h-4, radius=9, fill=color, outline="")
        if card is None:
            for x in range(22, w-10, 16):
                for y in range(22, int(h*.8), 16):
                    self.create_polygon(x, y-5, x+4, y, x, y+5, x-4, y, fill="#41606C")
            self.rounded(14, 14, w-9, h-9, radius=8, fill="", outline=GOLD)
        self.create_oval(17, h*.23, w-12, h*.79, fill="#FAF8EF",
                         outline=GOLD if card is None else "", width=3)
        if card is None:
            symbol, label = "S", "SWINTUS"
        else:
            symbol = {"reverse": "⇄", "snorer": "Zz", "grab": "+3", "color_change": "+"}.get(card.value, str(card.value))
            label = {"color_change": "COLOR CHANGE"}.get(card.value, str(card.value).upper())
            if isinstance(card.value, int):
                label = card.color.upper()
            corner = str(card.value) if isinstance(card.value, int) else symbol
            self.create_text(16, 17, text=corner, anchor="nw", fill="#FAF8EF", font=("Arial", 12, "bold"))
            if card.value == "color_change":
                for index, shade in enumerate(CARD_COLORS.values()):
                    self.create_arc(20, h*.29, w-15, h*.73, start=index*90,
                                    extent=90, fill=shade, outline="#FAF8EF", width=2)
                symbol = ""
        self.create_text(w/2, h*.5, text=symbol, fill=color,
                         font=("Arial", 44 if w > 100 else 32, "bold"))
        ink = BG if color == CARD_COLORS["yellow"] else TEXT
        self.create_text(w/2, h*.84, text=label, fill=ink,
                         font=("Arial", 10 if w > 100 else 7, "bold"))
        if active_color and active_color.upper() != label:
            self.create_text(w/2, h*.93, text=active_color.upper(),
                             fill="#FFFFFF", font=("Arial", 9, "bold"))


class SwintusGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SWINTUS | Card Game")
        self.root.geometry("1120x800")
        self.root.minsize(900, 800)
        self.root.configure(bg=BG)

        self.player_vars = [tk.StringVar(value=name) for name in DEFAULT_PLAYERS]
        self.mode = tk.StringVar(value="PvP")
        self.difficulty = tk.StringVar(value="Medium")
        self.sound_on = tk.BooleanVar(value=True)
        self.motion_on = tk.BooleanVar(value=True)
        self.bot_busy = False
        self.bot_job = None
        self.game = None
        self.game_over = False
        self.screen = None
        self._show_setup()

    def _clear_screen(self):
        if self.screen is not None:
            self.screen.destroy()
        self.screen = tk.Frame(self.root, bg=BG)
        self.screen.pack(fill="both", expand=True)

    @staticmethod
    def _button(parent, text, command, bg=PANEL_LIGHT, fg=TEXT, **kwargs):
        options = dict(
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=BORDER,
            activeforeground=TEXT,
            disabledforeground=MUTED,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Arial", 11, "bold"),
            padx=16,
            pady=10,
        )
        options.update(kwargs)
        return tk.Button(parent, **options)

    def _show_setup(self):
        """Player setup. More players means more entries, not new GUI code."""
        if self.bot_job is not None:
            self.root.after_cancel(self.bot_job)
            self.bot_job = None
        self.bot_busy = False
        self._clear_screen()

        tk.Label(
            self.screen, text="SWINTUS", bg=BG, fg=GOLD,
            font=("Arial", 38, "bold"),
        ).pack(pady=(56, 8))
        tk.Label(
            self.screen, text="A card game night starts here",
            bg=BG, fg=MUTED, font=("Arial", 14),
        ).pack(pady=(0, 34))

        panel = tk.Frame(self.screen, bg=PANEL, padx=28, pady=24)
        panel.pack(fill="x", padx=80)

        tk.Label(
            panel, text="SET UP YOUR TABLE", bg=PANEL, fg=TEXT,
            font=("Arial", 18, "bold"),
        ).pack(anchor="w", pady=(0, 7))
        tk.Label(
            panel,
            text="Add players, enter their names, and start playing.",
            bg=PANEL, fg=MUTED, font=("Arial", 11),
        ).pack(anchor="w", pady=(0, 16))

        modes = tk.Frame(panel, bg=PANEL)
        modes.pack(anchor="w", pady=(0, 12))
        for value, label in (("PvP", "Local players"), ("PvE", "Algorithmic bot"),
                             ("PvAI", "AI opponent")):
            tk.Radiobutton(modes, text=label, value=value, variable=self.mode,
                           bg=PANEL, fg=TEXT, selectcolor=PANEL_LIGHT,
                           activebackground=PANEL, activeforeground=TEXT,
                           font=("Arial", 11)).pack(side="left", padx=(0, 18))
        tk.Label(panel, text="Bot modes: first player is human; others are opponents.",
                 bg=PANEL, fg=MUTED).pack(anchor="w", pady=(0, 8))
        levels = tk.Frame(panel, bg=PANEL)
        levels.pack(anchor="w", pady=(0, 10))
        tk.Label(levels, text="Algorithmic bot", bg=PANEL, fg=GOLD).pack(side="left")
        for level in DIFFICULTIES:
            tk.Radiobutton(levels, text=level, value=level, variable=self.difficulty,
                           command=lambda: self.mode.set("PvE"), bg=PANEL, fg=TEXT,
                           selectcolor=PANEL_LIGHT, activebackground=PANEL,
                           activeforeground=TEXT).pack(side="left")
        entry_area = tk.Frame(panel, bg=PANEL)
        entry_area.pack(fill="both", expand=True)

        # Keep a manageable height when there are many players.
        columns = 2 if len(self.player_vars) > 5 else 1
        for i, name_var in enumerate(self.player_vars):
            column = i % columns
            row = i // columns
            item = tk.Frame(entry_area, bg=PANEL)
            item.grid(row=row, column=column, sticky="ew", padx=(0, 18), pady=5)
            entry_area.grid_columnconfigure(column, weight=1)

            tk.Label(
                item, text=f"{i + 1:02d}", bg=PANEL, fg=GOLD,
                font=("Arial", 12, "bold"), width=3,
            ).pack(side="left")
            entry = tk.Entry(
                item, textvariable=name_var, font=("Arial", 12),
                bg=PANEL_LIGHT, fg=TEXT, insertbackground=TEXT,
                relief="flat", highlightthickness=1,
                highlightbackground=BORDER, highlightcolor=GOLD,
            )
            entry.pack(side="left", fill="x", expand=True, ipady=7, padx=9)
            if len(self.player_vars) > 2:
                self._button(
                    item, "Remove", lambda index=i: self._remove_player(index),
                    bg=PANEL_LIGHT, fg=MUTED, padx=8, pady=7,
                ).pack(side="left")

        controls = tk.Frame(panel, bg=PANEL)
        controls.pack(fill="x", pady=(20, 0))
        add_btn = self._button(
            controls, "+ Add player", self._add_player,
            bg=PANEL_LIGHT, fg=TEXT,
        )
        add_btn.pack(side="left")
        if len(self.player_vars) >= MAX_PLAYERS:
            add_btn.config(state="disabled")

        self._button(
            controls, "START GAME", self._start_game,
            bg=GOLD, fg=BG, padx=26,
        ).pack(side="right")

        tk.Label(
            self.screen,
            text=f"{len(self.player_vars)} players selected  •  {CARDS_PER_PLAYER} cards each  •  2–{MAX_PLAYERS} players supported",
            bg=BG, fg=MUTED, font=("Arial", 10),
        ).pack(pady=20)

        extras = tk.Frame(self.screen, bg=BG)
        extras.pack(before=panel, pady=(0, 12))
        self._button(extras, "Statistics", self._show_stats).pack(side="left", padx=4)
        self._button(extras, "Tutorial", self._start_tutorial, bg=GREEN, fg=BG).pack(side="left", padx=4)

        for label, setting in (("Sound", self.sound_on), ("Motion", self.motion_on)):
            tk.Checkbutton(extras, text=label, variable=setting, bg=BG, fg=TEXT,
                           selectcolor=PANEL_LIGHT, activebackground=BG,
                           activeforeground=GREEN).pack(side="left")

    def _cue(self, name):
        if self.sound_on.get():
            play_sound(self.root, name)

    def _start_tutorial(self):
        self.practice = Tutorial()
        self._show_lesson()

    def _show_lesson(self):
        self._clear_screen()
        lesson = self.practice
        page = self.screen
        bar = tk.Frame(page, bg=BG)
        bar.pack(fill="x", padx=14, pady=10)
        self._button(bar, "Back to setup", self._show_setup).pack(side="left")
        self._button(bar, "Restart", self._start_tutorial).pack(side="right")
        if lesson.complete:
            tk.Label(page, text="You won the practice round!", bg=BG, fg=GREEN,
                     font=("Arial", 18, "bold")).pack(pady=25)
            self._button(page, "Set up a game", self._show_setup, bg=GOLD, fg=BG).pack()
            return
        tk.Label(page, text=f"Practice   {lesson.step+1} / {len(lesson.hints)}",
                 bg=BG, fg=GOLD, font=("Arial", 14, "bold")).pack()
        tk.Label(page, text=lesson.hints[lesson.step], bg=BG, fg=TEXT,
                 wraplength=420, font=("Arial", 12)).pack(pady=8)
        table = tk.Frame(page, bg=PANEL)
        table.pack(fill="x")
        tk.Label(table, text="Top card", bg=PANEL, fg=MUTED).pack()
        top = PlayingCard(table, lesson.game.discard_pile[-1])
        top.pack()
        if self.motion_on.get():
            top.slide_in(-48, 0)
        feedback = tk.Label(page, bg=BG, fg=GOLD, wraplength=420)
        feedback.pack(pady=4)

        def move(card=None):
            color = None
            if card and card.value == "color_change":
                color = self._choose_color()
                if color is None:
                    return
            hint = lesson.act(card, color)
            if hint:
                feedback.config(text=hint)
            else:
                self._cue("win" if lesson.complete else "play" if card else "draw")
                self._show_lesson()

        hand = tk.Frame(page, bg=BG)
        hand.pack()
        for card in lesson.player.hand:
            PlayingCard(hand, card, command=lambda c=card: move(c)).pack(side="left", padx=3)
        self._button(page, "Draw a card", move, bg=GOLD, fg=BG).pack(pady=8)

    def _show_stats(self):
        try:
            history = load_history()
        except OSError as error:
            messagebox.showwarning("Statistics", str(error))
            return
        if not history:
            messagebox.showinfo("Statistics", "Finish a game to see your results here.")
            return
        window = tk.Toplevel(self.root, bg=BG)
        window.title("Game statistics")
        window.transient(self.root)
        names = sorted({name for row in history for name in row["players"]})
        selector = ttk.Combobox(window, values=names, state="readonly")
        selector.set(history[-1]["players"][0])
        selector.pack(pady=(14, 6))
        summary = tk.Label(window, bg=BG, fg=GOLD, font=("Arial", 13, "bold"))
        summary.pack()
        plot = tk.Canvas(window, width=580, height=198, bg=PANEL, highlightthickness=0)
        plot.pack(padx=12, pady=10)

        def update_chart(event=None):
            wins, rates = player_trend(history, selector.get())
            total = len(rates)
            summary.config(text=f"{total} games    {wins} wins    {total-wins} losses    "
                                f"{rates[-1]:.1f}% win rate")
            plot.delete("all")
            split = 20 + 540 * wins / total
            plot.create_rectangle(20, 12, 560, 28, fill=CARD_COLORS["red"], width=0)
            plot.create_rectangle(20, 12, split, 28, fill=GREEN, width=0)
            plot.create_text(20, 42, text="Wins", fill=GREEN, anchor="w")
            plot.create_text(560, 42, text="Losses", fill="#ff98a4", anchor="e")
            for value in (0, 50, 100):
                y = 160 - value
                plot.create_text(46, y, text=f"{value}%", fill=MUTED, anchor="e")
                plot.create_line(54, y, 560, y, fill=BORDER)
            points = [(54 + 506*i/max(1, total-1), 160-rate) for i, rate in enumerate(rates)]
            if total > 1:
                plot.create_line(*points, fill=GOLD, width=2)
            x, y = points[-1]
            plot.create_oval(x-4, y-4, x+4, y+4, fill=GOLD)
            plot.create_text(290, 182, text="Cumulative win rate by game (oldest to newest)", fill=TEXT)

        selector.bind("<<ComboboxSelected>>", update_chart)
        update_chart()
        tk.Label(window, text="All games   /   newest first", bg=BG, fg=TEXT).pack()
        table = tk.Frame(window)
        table.pack(fill="both", expand=True, padx=12, pady=10)
        columns = ("Played", "Mode", "Winner", "Players")
        rows = ttk.Treeview(table, columns=columns, show="headings", height=8)
        for col, width in zip(columns, (145, 110, 125, 185)):
            rows.heading(col, text=col)
            rows.column(col, width=width)
        for i, row in enumerate(reversed(history)):
            rows.insert("", "end", iid=str(i), values=(row["time"].replace("T", " "), row["mode"],
                                           row["winner"], ", ".join(row["players"])))
        scroll = ttk.Scrollbar(table, command=rows.yview)
        rows.config(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        rows.pack(fill="both", expand=True)

        def watch(event=None):
            selection = rows.selection()
            if selection:
                self._watch_replay(window, history[-1 - int(selection[0])])

        rows.selection_set("0")
        rows.bind("<Double-1>", watch)
        self._button(window, "Replay selected game", watch, bg=GOLD, fg=BG).pack(pady=(0, 10))

    def _watch_replay(self, parent, record):
        frames = record.get("replay")
        if not frames:
            messagebox.showinfo("Replay", "This game predates replay recording.", parent=parent)
            return
        window = tk.Toplevel(parent, bg=BG)
        window.title("Replay  |  " + record["time"].replace("T", " "))
        window.transient(parent)
        heading = tk.Label(window, bg=BG, fg=GOLD, font=("Arial", 13, "bold"), wraplength=480)
        heading.pack(padx=16, pady=12)
        card = PlayingCard(window, large=True)
        card.pack()
        details = tk.Label(window, bg=BG, fg=TEXT, wraplength=480)
        details.pack(pady=10)
        controls = tk.Frame(window, bg=BG)
        controls.pack(padx=12, pady=12)
        position = 0
        job = None

        def render():
            frame = frames[position]
            last = position == len(frames) - 1
            title = frame["action"] + (f"  •  {record['winner']} wins!" if last else "")
            heading.config(text=f"{position + 1} / {len(frames)}    {title}")
            card.paint(Card(*frame["top"]), active_color=frame["color"])
            counts = "   •   ".join(f"{p} ({n})" for p, n in zip(record["players"], frame["counts"]))
            direction = "Clockwise" if frame["direction"] == 1 else "Counterclockwise"
            details.config(text=f"{direction}    •    {frame['deck']} in draw pile\n{counts}")
            previous.config(state="normal" if position else "disabled")
            forward.config(state="disabled" if last else "normal")

        def pause():
            nonlocal job
            if job is not None:
                window.after_cancel(job)
                job = None
            play.config(text="Play")

        def step(delta):
            nonlocal position
            pause()
            position = max(0, min(position + delta, len(frames) - 1))
            render()

        def tick():
            nonlocal job, position
            job = None
            position += 1
            render()
            schedule()

        def schedule():
            nonlocal job
            if position == len(frames) - 1:
                pause()
                return
            play.config(text="Pause")
            job = window.after(int(1200 / float(speed.get()[:-1])), tick)

        def toggle():
            if job is not None:
                pause()
                return
            if position == len(frames) - 1:
                step(-position)
            schedule()

        previous = self._button(controls, "Previous", lambda: step(-1))
        play = self._button(controls, "Play", toggle, bg=GREEN, fg=BG, width=6)
        forward = self._button(controls, "Next", lambda: step(1))
        speed = ttk.Combobox(controls, values=("0.5x", "1x", "2x", "4x"), state="readonly", width=5)
        speed.set("1x")
        for control in (previous, play, forward, speed):
            control.pack(side="left", padx=4)
        def cleanup(event):
            if event.widget is window and job is not None:
                window.after_cancel(job)

        window.bind("<Destroy>", cleanup)
        render()

    def _add_player(self):
        if len(self.player_vars) < MAX_PLAYERS:
            self.player_vars.append(
                tk.StringVar(value=f"Player {len(self.player_vars) + 1}")
            )
            self._show_setup()

    def _remove_player(self, index):
        if len(self.player_vars) > 2:
            del self.player_vars[index]
            self._show_setup()

    def _start_game(self):
        names = [var.get().strip() for var in self.player_vars]
        if any(not name for name in names):
            messagebox.showwarning("Player names", "Please enter a name for every player.")
            return
        if len(set(name.lower() for name in names)) != len(names):
            messagebox.showwarning("Player names", "Please use different names for each player.")
            return

        if self.mode.get() == "PvAI" and not all(
            os.environ.get(key, "").strip() for key in ("GROQ_API_KEY", "GROQ_MODEL")
        ):
            messagebox.showwarning("AI setup", "Set GROQ_API_KEY and GROQ_MODEL before starting AI mode. See README.")
            return
        self.game = Game()
        for index, name in enumerate(names):
            self.game.add_player(name, is_bot=self.mode.get() == "PvE" and index > 0,
                                 is_ai=self.mode.get() == "PvAI" and index > 0,
                                 difficulty=self.difficulty.get())

        # For larger groups, combine enough deck sets to deal 8 per player and start the discard pile.
        cards_needed = len(names) * CARDS_PER_PLAYER + 1
        while len(self.game.deck.cards) < cards_needed:
            self.game.deck.create_deck()

        self.game.start(record=True)
        self._cue("deal")
        self.last_top = None
        self.game_over = False
        self._build_game_screen()
        self.refresh_gui()

    def _show_hint(self):
        if self.game_over or self.bot_busy or isinstance(self.game.get_current_player(), Bot):
            return
        messagebox.showinfo("Move analysis", hint(self.game), parent=self.root)

    def _build_game_screen(self):
        self._clear_screen()
        page = tk.Frame(self.screen, bg=BG)
        page.pack(fill="both", expand=True, padx=26, pady=18)

        header = tk.Frame(page, bg=BG)
        header.pack(fill="x", pady=(0, 5))
        titles = tk.Frame(header, bg=BG)
        titles.pack(side="left")
        tk.Label(
            titles, text="SWINTUS", fg=GOLD, bg=BG,
            font=("Arial", 26, "bold"),
        ).pack(anchor="w")
        tk.Label(
            titles, text="THE CARD TABLE", fg=GREEN, bg=BG,
            font=("Arial", 9, "bold"),
        ).pack(anchor="w")

        self._button(
            header, "NEW GAME", self._show_setup, bg=PANEL_LIGHT,
        ).pack(side="right", padx=(12, 0))
        self.hint_button = self._button(header, "Hint", self._show_hint, bg=GREEN, fg=BG)
        self.hint_button.pack(side="right")
        tk.Checkbutton(header, text="Sound", variable=self.sound_on, bg=BG, fg=TEXT,
                       selectcolor=PANEL_LIGHT, activebackground=BG,
                       activeforeground=GREEN).pack(side="right", padx=8)

        tk.Label(
            page, text="PLAYERS", bg=BG, fg=MUTED,
            font=("Arial", 10, "bold"),
        ).pack(anchor="w", pady=(2, 4))
        self.players_frame = tk.Frame(page, bg=BG)
        self.players_frame.pack(fill="x", pady=(0, 14))

        table = tk.Frame(page, bg=PANEL, padx=20, pady=8,
                         highlightthickness=1, highlightbackground=BORDER)
        table.pack(fill="both", expand=True)
        self.table_info = tk.Label(
            table, text="",
            bg=PANEL, fg=MUTED, font=("Arial", 10, "bold"),
        )
        self.table_info.pack(pady=(0, 5))

        middle = tk.Frame(table, bg=PANEL)
        middle.pack(expand=True)
        draw_section = tk.Frame(middle, bg=PANEL)
        draw_section.pack(side="left", padx=20)
        self.draw_button = PlayingCard(draw_section, command=self.draw_card, large=True)
        self.draw_button.pack()
        tk.Label(
            draw_section, text="DRAW PILE", bg=PANEL, fg=MUTED,
            font=("Arial", 10, "bold"),
        ).pack(pady=(8, 0))

        discard_section = tk.Frame(middle, bg=PANEL)
        discard_section.pack(side="left", padx=20)
        self.discard_label = PlayingCard(discard_section, large=True)
        self.discard_label.pack()
        tk.Label(
            discard_section, text="DISCARD PILE", bg=PANEL, fg=MUTED,
            font=("Arial", 10, "bold"),
        ).pack(pady=(8, 0))

        self.active_color_label = tk.Label(
            table, text="", bg=PANEL_LIGHT, fg=TEXT,
            font=("Arial", 11, "bold"), padx=16, pady=6,
        )
        self.active_color_label.pack(pady=(8, 0))

        self.status_label = tk.Label(
            table, text="", bg=PANEL, fg=GREEN,
            font=("Arial", 12, "bold"),
        )
        self.status_label.pack(pady=(13, 1))

        hand_panel = tk.Frame(page, bg=PANEL, padx=18, pady=6)
        hand_panel.pack(fill="x", pady=(6, 0))
        self.hand_title = tk.Label(
            hand_panel, text="", bg=PANEL, fg=TEXT,
            font=("Arial", 16, "bold"),
        )
        self.hand_title.pack(anchor="w", pady=(0, 10))

        self.hand_canvas = tk.Canvas(
            hand_panel, bg=PANEL, height=156,
            highlightthickness=0, bd=0,
        )
        self.hand_canvas.pack(fill="x")
        self.hand_content = tk.Frame(self.hand_canvas, bg=PANEL)
        self.hand_canvas.create_window(
            (0, 0), window=self.hand_content, anchor="nw",
        )
        self.hand_content.bind(
            "<Configure>",
            lambda event: self.hand_canvas.configure(
                scrollregion=self.hand_canvas.bbox("all")
            ),
        )
        scroll = tk.Scrollbar(
            hand_panel, orient="horizontal", command=self.hand_canvas.xview,
        )
        scroll.pack(fill="x", pady=(5, 0))
        self.hand_canvas.configure(xscrollcommand=scroll.set)
        tk.Label(
            hand_panel, text="Playable cards are highlighted. Scroll to see more cards.",
            bg=PANEL, fg=MUTED, font=("Arial", 10),
        ).pack(anchor="w", pady=(6, 0))

    def _draw_player_tiles(self):
        for child in self.players_frame.winfo_children():
            child.destroy()
        players = self.game.players
        columns = min(len(players), 5)
        for col in range(columns):
            self.players_frame.grid_columnconfigure(col, weight=1, uniform="player")

        for index, player in enumerate(players):
            active = index == self.game.current_player_index
            tile = tk.Frame(
                self.players_frame,
                bg=PANEL_LIGHT if active else PANEL,
                highlightthickness=2 if active else 1,
                highlightbackground=GOLD if active else BORDER,
                padx=11, pady=10,
            )
            tile.grid(
                row=index // columns, column=index % columns,
                padx=4, pady=4, sticky="nsew",
            )
            role = "AI" if isinstance(player, AIBot) else (
                player.difficulty.upper() + " BOT" if isinstance(player, Bot) else "PLAYER"
            )
            tk.Label(
                tile, text=("● " if active else "") + role,
                bg=tile["bg"], fg=GOLD if active else MUTED,
                font=("Arial", 9, "bold"),
            ).pack(anchor="w")
            tk.Label(
                tile, text=player.name, bg=tile["bg"], fg=TEXT,
                font=("Arial", 13, "bold"), anchor="w",
            ).pack(anchor="w", pady=(4, 2))
            tk.Label(
                tile, text="LAST CARD" if len(player.hand) == 1 else f"{len(player.hand)} cards remaining",
                bg=tile["bg"], fg=GOLD if len(player.hand) == 1 else MUTED, font=("Arial", 10),
            ).pack(anchor="w")

    def refresh_gui(self, notice=None, drew=False):
        current = self.game.get_current_player()
        self.hint_button.config(state="disabled" if self.game_over or isinstance(current, Bot) else "normal")
        top_card = self.game.discard_pile[-1]
        self._draw_player_tiles()
        self.discard_label.paint(top_card, active_color=self.game.active_color)
        direction = "Clockwise" if self.game.dir == 1 else "Counterclockwise"
        self.table_info.config(text=f"{direction}    •    {len(self.game.deck.cards)} in draw pile")
        changed = self.last_top is not top_card
        if self.game_over:
            if self.game.has_winner():
                self._cue("win")
        elif changed and self.last_top is not None:
            self._cue("play" if isinstance(top_card.value, int) else "special")
        elif drew:
            self._cue("draw")
        if self.motion_on.get():
            if changed:
                self.discard_label.slide_in(-90 * self.game.dir, 18)
            if drew:
                self.draw_button.paint()
                self.draw_button.slide_in(0, -55)
        self.last_top = top_card
        active_color = self.game.active_color
        self.active_color_label.config(
            text=f"{'CHOSEN COLOR' if top_card.value == 'color_change' else 'ACTIVE COLOR'}: {active_color.upper()}",
            bg=CARD_COLORS.get(active_color, PANEL_LIGHT),
            fg=BG if active_color == "yellow" else TEXT,
        )
        self.hand_title.config(
            text=f"{current.name}'s hand  •  {len(current.hand)} cards"
        )

        for child in self.hand_content.winfo_children():
            child.destroy()
        for index, card in enumerate([] if isinstance(current, Bot) else current.hand):
            playable = not self.game_over and self.game.can_play_card(card)
            tile = PlayingCard(
                self.hand_content, card=card, playable=playable,
                command=(lambda chosen=card: self.play_card(chosen)) if playable else None,
            )
            tile.pack(side="left", padx=(0, 9), pady=4)
            if self.motion_on.get() and not self.game_over:
                tile.slide_in(0, 48, min(index, 10) * 18)

        self.hand_canvas.xview_moveto(0)
        self.draw_button.command = (
            self.draw_card if not self.game_over and not isinstance(current, Bot) else None
        )
        self.status_label.config(
            text=notice or f"{current.name}'s turn — choose a matching card or draw a card"
        )

        if isinstance(current, Bot) and not self.game_over and self.bot_job is None and not self.bot_busy:
            self.status_label.config(text=f"{current.name} is thinking...")
            self.bot_job = self.root.after(700, self._bot_turn)

    def _bot_turn(self):
        self.bot_job = None
        if self.game_over or not isinstance(self.game.get_current_player(), Bot):
            return
        game = self.game
        player = game.get_current_player()
        previous_count = len(player.hand)
        self.bot_busy = True
        results = queue.Queue()

        def run_turn():
            try:
                results.put((game.take_turn(), None))
            except Exception:
                results.put((None, "The bot turn failed. Start a new game."))

        def poll():
            if self.game is not game or not self.screen.winfo_exists():
                return
            try:
                notice, error = results.get_nowait()
            except queue.Empty:
                self.bot_job = self.root.after(100, poll)
                return
            self.bot_job = None
            self.bot_busy = False
            if error:
                self.game_over = True
                self.refresh_gui(error)
                return
            if isinstance(player, AIBot) and player.last_error:
                notice += " | " + player.last_error
            winner = game.has_winner()
            if winner:
                self._finish_game(winner)
            else:
                played = game.discard_pile[-1] is not self.last_top
                drew = len(player.hand) + int(played) > previous_count
                self.refresh_gui(notice, drew=drew)

        threading.Thread(target=run_turn, daemon=True).start()
        self.bot_job = self.root.after(100, poll)

    def _finish_game(self, winner):
        if self.game_over:
            return
        self.game_over = True
        mode = self.mode.get()
        if mode == "PvE":
            mode += " / " + self.difficulty.get()
        try:
            save_result([p.name for p in self.game.players], winner.name, mode, replay=self.game.replay)
        except OSError as error:
            messagebox.showwarning("Result could not be saved", str(error))
        if self.bot_job is not None:
            self.root.after_cancel(self.bot_job)
            self.bot_job = None
        self.refresh_gui(f"{winner.name} wins! Congratulations!")
        if messagebox.askyesno(
            "Game over", f"{winner.name} wins!\n\nWould you like to play again?",
            parent=self.root,
        ):
            self._start_game()

    def _choose_color(self):
        selected = {"color": None}

        dialog = tk.Toplevel(self.root)
        dialog.title("Color Change")
        dialog.configure(bg=PANEL)
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(
            dialog,
            text="Choose the next color",
            bg=PANEL,
            fg=TEXT,
            font=("Arial", 16, "bold"),
        ).pack(padx=25, pady=(20, 12))

        buttons = tk.Frame(dialog, bg=PANEL)
        buttons.pack(padx=20, pady=(0, 20))

        for color, bg_color in CARD_COLORS.items():

            def select(chosen=color):
                selected["color"] = chosen
                dialog.destroy()

            self._button(
                buttons,
                color.upper(),
                select,
                bg=bg_color,
                fg=BG if color == "yellow" else TEXT,
                width=10,
            ).pack(side="left", padx=5)

        self.root.wait_window(dialog)
        return selected["color"]


    def play_card(self, card):
        if self.game_over or isinstance(self.game.get_current_player(), Bot):
            return
        player = self.game.get_current_player()
        chosen_color = None
        if card.value == "color_change":
            chosen_color = self._choose_color()

            # Player closed the popup without selecting
            if chosen_color is None:
                return
        if not self.game.play_card(player, card, chosen_color=chosen_color):
            messagebox.showinfo(
                "Invalid move", "Choose a card matching the color or number."
            )
            return

        winner = self.game.has_winner()
        if winner:
            self._finish_game(winner)
            return

        self.game.next_player()
        self.refresh_gui()

    def draw_card(self):
        if self.game_over or isinstance(self.game.get_current_player(), Bot):
            return
        player = self.game.get_current_player()
        top_card = self.game.discard_pile[-1]
        if any(self.game.can_play_card(card) for card in player.hand):
            messagebox.showinfo(
                "Playable cards", "You already have a matching card. Play it first!"
            )
            return

        try:
            drawn = self.game.draw_card_for_player(player)
        except ValueError:
            self.game.next_player()
            self.refresh_gui("No cards left to draw. Turn passed.")
            return

        if self.game.can_play_card(drawn):
            self.refresh_gui(f"{player.name} drew a playable card — you can play it now!", drew=True)
        else:
            self.game.next_player()
            self.refresh_gui(drew=True)


def main():
    root = tk.Tk()
    SwintusGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
