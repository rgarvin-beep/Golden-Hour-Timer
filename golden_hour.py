import tkinter as tk
from tkinter import messagebox, scrolledtext
import json
import os
import sys
from datetime import datetime

if getattr(sys, 'frozen', False):
    # Running as compiled .exe -> save in the exact same folder as the .exe
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    # Running as raw .py script -> save in the script's folder
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

LOG_FILE = os.path.join(APP_DIR, "golden_hour_log.json")

# Color Palette (Warm, calm focus theme)
BG_MAIN = "#1C1B18"
BG_CARD = "#262420"
BG_INPUT = "#32302B"
FG_TEXT = "#F4F1EA"
FG_MUTED = "#A6A095"
ACCENT_GOLD = "#D99B26"
ACCENT_HOVER = "#E8AD3B"
ACCENT_GREEN = "#5A9367"


class GoldenHourApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Golden Hour — Deep Work Companion")
        self.root.geometry("560x660")
        self.root.configure(bg=BG_MAIN)
        self.root.resizable(False, False)

        # Session State
        self.duration_minutes = tk.IntVar(value=50)
        self.remaining_seconds = 0
        self.timer_running = False
        self.timer_id = None

        self.ideal_var = tk.StringVar()
        self.goal_var = tk.StringVar()
        self.reframe_var = tk.StringVar()

        self.container = tk.Frame(self.root, bg=BG_MAIN)
        self.container.pack(fill="both", expand=True, padx=28, pady=24)

        self.show_setup_screen()

    def clear_container(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        for widget in self.container.winfo_children():
            widget.destroy()

    # ---------------------------------------------------------
    # SCREEN 1: SETUP (Meaning -> Effort -> Attention)
    # ---------------------------------------------------------
    def show_setup_screen(self):
        self.clear_container()

        # Header
        header = tk.Frame(self.container, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 16))

        tk.Label(
            header, text="GOLDEN HOUR", font=("Helvetica", 18, "bold"),
            fg=ACCENT_GOLD, bg=BG_MAIN
        ).pack(side="left")

        tk.Button(
            header, text="Past Sessions", font=("Helvetica", 10),
            fg=FG_MUTED, bg=BG_CARD, activebackground=BG_INPUT, activeforeground=FG_TEXT,
            bd=0, padx=10, pady=4, cursor="hand2", command=self.show_history_screen
        ).pack(side="right")

        tk.Label(
            self.container,
            text="Frame your work with a higher ideal before starting the clock.",
            font=("Helvetica", 11), fg=FG_MUTED, bg=BG_MAIN, anchor="w"
        ).pack(fill="x", pady=(0, 18))

        # 1. Ideal / Virtue
        self._build_input_block(
            "1. IDEAL / VIRTUE (Meaning)",
            "Who are you doing this for, or what virtue are you practicing? (e.g., Generosity, Craftsmanship)",
            self.ideal_var
        )

        # 2. Concrete Goal
        self._build_input_block(
            "2. CONCRETE GOAL (Attention)",
            "What specific output will be finished when the timer ends?",
            self.goal_var
        )

        # 3. Reframe Obstacle
        self._build_input_block(
            "3. REFRAME AN OBSTACLE (Effort)",
            "What resistance or distraction do you expect, and how is it an opportunity to grow?",
            self.reframe_var
        )

        # Duration Picker
        dur_frame = tk.Frame(self.container, bg=BG_CARD, padx=16, pady=12)
        dur_frame.pack(fill="x", pady=(8, 22))

        tk.Label(
            dur_frame, text="SESSION LENGTH (MINUTES)", font=("Helvetica", 9, "bold"),
            fg=FG_MUTED, bg=BG_CARD
        ).pack(side="left")

        for mins in [25, 45, 50, 60, 90]:
            rb = tk.Radiobutton(
                dur_frame, text=f"{mins}m", variable=self.duration_minutes, value=mins,
                font=("Helvetica", 10, "bold"), fg=FG_TEXT, bg=BG_CARD,
                selectcolor=BG_INPUT, activebackground=BG_CARD, activeforeground=ACCENT_GOLD,
                indicatoron=False, bd=0, padx=10, pady=4, cursor="hand2"
            )
            rb.pack(side="right", padx=3)

        # Start Button
        tk.Button(
            self.container, text="Begin Golden Hour", font=("Helvetica", 12, "bold"),
            fg="#1C1B18", bg=ACCENT_GOLD, activebackground=ACCENT_HOVER,
            bd=0, pady=12, cursor="hand2", command=self.start_session
        ).pack(fill="x")

    def _build_input_block(self, title, hint, text_var):
        frame = tk.Frame(self.container, bg=BG_MAIN)
        frame.pack(fill="x", pady=(0, 14))

        tk.Label(
            frame, text=title, font=("Helvetica", 9, "bold"),
            fg=ACCENT_GOLD, bg=BG_MAIN, anchor="w"
        ).pack(fill="x")

        tk.Label(
            frame, text=hint, font=("Helvetica", 9),
            fg=FG_MUTED, bg=BG_MAIN, anchor="w"
        ).pack(fill="x", pady=(1, 5))

        entry = tk.Entry(
            frame, textvariable=text_var, font=("Helvetica", 11),
            fg=FG_TEXT, bg=BG_INPUT, insertbackground=FG_TEXT,
            bd=0, highlightthickness=1, highlightbackground="#45423B", highlightcolor=ACCENT_GOLD
        )
        entry.pack(fill="x", ipady=8, ipadx=8)

    # ---------------------------------------------------------
    # SCREEN 2: ACTIVE FOCUS TIMER
    # ---------------------------------------------------------
    def start_session(self):
        if not self.goal_var.get().strip():
            messagebox.showwarning("Missing Goal", "Define a concrete goal for this Golden Hour before starting.")
            return

        self.remaining_seconds = self.duration_minutes.get() * 60
        self.timer_running = True
        self.show_timer_screen()
        self.tick()

    def show_timer_screen(self):
        self.clear_container()

        # Ideal Banner
        ideal_text = self.ideal_var.get().strip() or "Excellence & Presence"
        tk.Label(
            self.container, text=f"IDEAL: {ideal_text.upper()}",
            font=("Helvetica", 10, "bold"), fg=ACCENT_GOLD, bg=BG_MAIN
        ).pack(pady=(10, 4))

        # Goal Display
        tk.Label(
            self.container, text=self.goal_var.get().strip(),
            font=("Helvetica", 15, "bold"), fg=FG_TEXT, bg=BG_MAIN,
            wraplength=480, justify="center"
        ).pack(pady=(0, 24))

        # Countdown Clock Card
        clock_card = tk.Frame(self.container, bg=BG_CARD, padx=30, pady=36)
        clock_card.pack(fill="x", pady=10)

        self.clock_label = tk.Label(
            clock_card, text=self.format_time(self.remaining_seconds),
            font=("Courier", 54, "bold"), fg=FG_TEXT, bg=BG_CARD
        )
        self.clock_label.pack()

        self.status_label = tk.Label(
            clock_card, text="Single-tasking in progress...",
            font=("Helvetica", 10), fg=ACCENT_GREEN, bg=BG_CARD
        )
        self.status_label.pack(pady=(8, 0))

        # Reframe Reminder Box
        if self.reframe_var.get().strip():
            reframe_card = tk.Frame(self.container, bg=BG_CARD, padx=16, pady=12)
            reframe_card.pack(fill="x", pady=(18, 0))

            tk.Label(
                reframe_card, text="YOUR REFRAME", font=("Helvetica", 8, "bold"),
                fg=FG_MUTED, bg=BG_CARD, anchor="w"
            ).pack(fill="x")

            tk.Label(
                reframe_card, text=self.reframe_var.get().strip(),
                font=("Helvetica", 10, "italic"), fg=FG_TEXT, bg=BG_CARD,
                wraplength=460, justify="left", anchor="w"
            ).pack(fill="x", pady=(4, 0))

        # Controls
        btn_row = tk.Frame(self.container, bg=BG_MAIN)
        btn_row.pack(fill="x", pady=(28, 0))

        self.pause_btn = tk.Button(
            btn_row, text="Pause", font=("Helvetica", 11, "bold"),
            fg=FG_TEXT, bg=BG_CARD, activebackground=BG_INPUT,
            bd=0, pady=10, width=14, cursor="hand2", command=self.toggle_pause
        )
        self.pause_btn.pack(side="left", expand=True, padx=(0, 6))

        tk.Button(
            btn_row, text="Complete & Reflect", font=("Helvetica", 11, "bold"),
            fg="#1C1B18", bg=ACCENT_GOLD, activebackground=ACCENT_HOVER,
            bd=0, pady=10, width=18, cursor="hand2", command=self.finish_timer
        ).pack(side="right", expand=True, padx=(6, 0))

    def format_time(self, seconds):
        mins, secs = divmod(seconds, 60)
        return f"{mins:02d}:{secs:02d}"

    def tick(self):
        if self.timer_running and self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.clock_label.config(text=self.format_time(self.remaining_seconds))
            self.timer_id = self.root.after(1000, self.tick)
        elif self.remaining_seconds == 0 and self.timer_running:
            self.timer_running = False
            self.root.bell()
            self.show_reflection_screen()

    def toggle_pause(self):
        if self.timer_running:
            self.timer_running = False
            self.pause_btn.config(text="Resume")
            self.status_label.config(text="Paused", fg=ACCENT_GOLD)
        else:
            self.timer_running = True
            self.pause_btn.config(text="Pause")
            self.status_label.config(text="Single-tasking in progress...", fg=ACCENT_GREEN)
            self.tick()

    def finish_timer(self):
        self.timer_running = False
        self.show_reflection_screen()

    # ---------------------------------------------------------
    # SCREEN 3: POST-SESSION REFLECTION
    # ---------------------------------------------------------
    def show_reflection_screen(self):
        self.clear_container()

        tk.Label(
            self.container, text="SESSION COMPLETE", font=("Helvetica", 16, "bold"),
            fg=ACCENT_GOLD, bg=BG_MAIN, anchor="w"
        ).pack(fill="x", pady=(0, 6))

        tk.Label(
            self.container,
            text=f"Goal: {self.goal_var.get().strip()}",
            font=("Helvetica", 11, "bold"), fg=FG_TEXT, bg=BG_MAIN,
            wraplength=490, justify="left", anchor="w"
        ).pack(fill="x", pady=(0, 18))

        tk.Label(
            self.container,
            text="REFLECTION: What went well? Where did your attention drift, and what will you adjust next time?",
            font=("Helvetica", 10), fg=FG_MUTED, bg=BG_MAIN,
            wraplength=490, justify="left", anchor="w"
        ).pack(fill="x", pady=(0, 8))

        self.reflection_box = scrolledtext.ScrolledText(
            self.container, height=10, font=("Helvetica", 11),
            fg=FG_TEXT, bg=BG_INPUT, insertbackground=FG_TEXT,
            bd=0, padx=10, pady=10, wrap="word"
        )
        self.reflection_box.pack(fill="x", pady=(0, 20))
        self.reflection_box.focus()

        tk.Button(
            self.container, text="Save Session & Start New", font=("Helvetica", 12, "bold"),
            fg="#1C1B18", bg=ACCENT_GOLD, activebackground=ACCENT_HOVER,
            bd=0, pady=12, cursor="hand2", command=self.save_and_reset
        ).pack(fill="x")

    def save_and_reset(self):
        elapsed_mins = max(1, self.duration_minutes.get() - (self.remaining_seconds // 60))
        entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "duration_minutes": elapsed_mins,
            "ideal": self.ideal_var.get().strip(),
            "goal": self.goal_var.get().strip(),
            "reframe": self.reframe_var.get().strip(),
            "reflection": self.reflection_box.get("1.0", "end").strip()
        }

        history = []
        if os.path.exists(LOG_FILE):
            try:
                with open(LOG_FILE, "r", encoding="utf-8") as f:
                    history = json.load(f)
            except (json.JSONDecodeError, IOError):
                history = []

        history.insert(0, entry)
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2)

        # Reset fields for next session
        self.ideal_var.set("")
        self.goal_var.set("")
        self.reframe_var.set("")
        self.show_setup_screen()

    # ---------------------------------------------------------
    # SCREEN 4: PAST SESSIONS LOG
    # ---------------------------------------------------------
    def show_history_screen(self):
        self.clear_container()

        header = tk.Frame(self.container, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 14))

        tk.Label(
            header, text="PAST GOLDEN HOURS", font=("Helvetica", 15, "bold"),
            fg=ACCENT_GOLD, bg=BG_MAIN
        ).pack(side="left")

        tk.Button(
            header, text="← Back", font=("Helvetica", 10, "bold"),
            fg=FG_TEXT, bg=BG_CARD, bd=0, padx=12, pady=4,
            cursor="hand2", command=self.show_setup_screen
        ).pack(side="right")

        log_display = scrolledtext.ScrolledText(
            self.container, font=("Helvetica", 10), fg=FG_TEXT, bg=BG_CARD,
            bd=0, padx=14, pady=14, wrap="word"
        )
        log_display.pack(fill="both", expand=True)

        if not os.path.exists(LOG_FILE):
            log_display.insert("end", "No completed Golden Hours logged yet.")
        else:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                history = json.load(f)
            if not history:
                log_display.insert("end", "No completed Golden Hours logged yet.")
            for item in history:
                log_display.insert("end", f"{item['timestamp']}  •  {item['duration_minutes']} min\n")
                if item.get("ideal"):
                    log_display.insert("end", f"Ideal: {item['ideal']}\n")
                log_display.insert("end", f"Goal: {item['goal']}\n")
                if item.get("reflection"):
                    log_display.insert("end", f"Reflection: {item['reflection']}\n")
                log_display.insert("end", "-" * 52 + "\n\n")

        log_display.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = GoldenHourApp(root)
    root.mainloop()