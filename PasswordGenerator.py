# ============================================================
#  TASK 3 — PASSWORD GENERATOR APPLICATION  (Tkinter)
# ============================================================

import tkinter as tk
from tkinter import messagebox
import random
import string
import pyperclip   # for copy-to-clipboard  (pip install pyperclip)

# Color Palette
BG_MAIN    = "#1e1e2e"
BG_PANEL   = "#2a2a3e"
BG_ENTRY   = "#313145"
FG_WHITE   = "#cdd6f4"
FG_ACCENT  = "#cba6f7"   # purple accent
FG_MUTED   = "#6c7086"
BTN_GEN    = "#a6e3a1"   # green  – Generate
BTN_COPY   = "#89b4fa"   # blue   – Copy
BTN_CLEAR  = "#f38ba8"   # red    – Clear

# Strengthening colours
STR_WEAK   = "#f38ba8"   # red
STR_FAIR   = "#fab387"   # orange
STR_GOOD   = "#f9e2af"   # yellow
STR_STRONG = "#a6e3a1"   # green


# CLASS: PasswordGenerator
class PasswordGenerator:

    def __init__(self, root):
        self.root = root
        self.root.title("🔐  Password Generator")
        self.root.geometry("480x620")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_MAIN)

        self._build_header()
        self._build_length_section()
        self._build_options_section()
        self._build_output_section()
        self._build_strength_bar()
        self._build_buttons()
        self._build_history_section()


    # UI Builders

    def _build_header(self):
        frame = tk.Frame(self.root, bg=BG_PANEL, pady=14)
        frame.pack(fill="x")

        tk.Label(frame, text="🔐  Password Generator",
                 font=("Segoe UI", 20, "bold"),
                 bg=BG_PANEL, fg=FG_ACCENT).pack()

        tk.Label(frame, text="Generate strong, random passwords instantly.",
                 font=("Segoe UI", 10),
                 bg=BG_PANEL, fg=FG_MUTED).pack()


    def _build_length_section(self):
        """Slider to pick password length (6 – 64)."""
        frame = tk.Frame(self.root, bg=BG_MAIN, padx=20, pady=14)
        frame.pack(fill="x")

        top_row = tk.Frame(frame, bg=BG_MAIN)
        top_row.pack(fill="x")

        tk.Label(top_row, text="Password Length",
                 font=("Segoe UI", 11, "bold"),
                 bg=BG_MAIN, fg=FG_WHITE).pack(side="left")

        # Live length counter on the right
        self.length_var = tk.IntVar(value=16)
        self.length_label = tk.Label(top_row,
                 text="16",
                 font=("Segoe UI", 13, "bold"),
                 bg=BG_MAIN, fg=FG_ACCENT)
        self.length_label.pack(side="right")

        # Slider
        self.length_slider = tk.Scale(
            frame,
            from_=6, to=64,
            orient="horizontal",
            variable=self.length_var,
            bg=BG_MAIN, fg=FG_WHITE,
            troughcolor=BG_PANEL,
            highlightthickness=0,
            sliderrelief="flat",
            command=self._on_slider_move,
        )
        self.length_slider.pack(fill="x", pady=(4, 0))


    def _build_options_section(self):
        """Checkboxes for character types to include."""
        frame = tk.Frame(self.root, bg=BG_PANEL, padx=20, pady=14)
        frame.pack(fill="x", padx=20, pady=(0, 6))

        tk.Label(frame, text="Include Characters",
                 font=("Segoe UI", 11, "bold"),
                 bg=BG_PANEL, fg=FG_WHITE).pack(anchor="w", pady=(0, 8))

        # BooleanVars for each character type
        self.use_upper  = tk.BooleanVar(value=True)
        self.use_lower  = tk.BooleanVar(value=True)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_symbols= tk.BooleanVar(value=True)

        options = [
            ("🔠  Uppercase Letters  (A–Z)", self.use_upper),
            ("🔡  Lowercase Letters  (a–z)", self.use_lower),
            ("🔢  Numbers            (0–9)", self.use_digits),
            ("🔣  Symbols     (!@#$%^&*...)", self.use_symbols),
        ]

        for (label, var) in options:
            tk.Checkbutton(
                frame,
                text=label,
                variable=var,
                font=("Segoe UI", 10),
                bg=BG_PANEL, fg=FG_WHITE,
                selectcolor=BG_MAIN,
                activebackground=BG_PANEL,
                activeforeground=FG_WHITE,
                cursor="hand2",
            ).pack(anchor="w", pady=2)


    def _build_output_section(self):
        """Display box showing the generated password."""
        frame = tk.Frame(self.root, bg=BG_MAIN, padx=20, pady=10)
        frame.pack(fill="x")

        tk.Label(frame, text="Generated Password",
                 font=("Segoe UI", 11, "bold"),
                 bg=BG_MAIN, fg=FG_WHITE).pack(anchor="w")

        self.password_var = tk.StringVar(value="")
        self.password_entry = tk.Entry(
            frame,
            textvariable=self.password_var,
            font=("Courier New", 14, "bold"),
            bg=BG_ENTRY, fg=FG_ACCENT,
            insertbackground=FG_ACCENT,
            relief="flat", bd=8,
            state="readonly",          # user can see but not accidentally edit
            readonlybackground=BG_ENTRY,
        )
        self.password_entry.pack(fill="x", pady=(4, 0))


    def _build_strength_bar(self):
        """Visual password-strength indicator."""
        frame = tk.Frame(self.root, bg=BG_MAIN, padx=20, pady=6)
        frame.pack(fill="x")

        bar_row = tk.Frame(frame, bg=BG_MAIN)
        bar_row.pack(fill="x")

        tk.Label(bar_row, text="Strength:",
                 font=("Segoe UI", 10),
                 bg=BG_MAIN, fg=FG_MUTED).pack(side="left")

        self.strength_label = tk.Label(bar_row, text="—",
                 font=("Segoe UI", 10, "bold"),
                 bg=BG_MAIN, fg=FG_MUTED)
        self.strength_label.pack(side="right")

        # Four coloured blocks = strength segments
        seg_frame = tk.Frame(frame, bg=BG_MAIN)
        seg_frame.pack(fill="x", pady=(4, 0))

        self.seg_bars = []
        for _ in range(4):
            seg = tk.Frame(seg_frame, bg=BG_PANEL, height=8, width=80)
            seg.pack(side="left", padx=2)
            seg.pack_propagate(False)
            self.seg_bars.append(seg)


    def _build_buttons(self):
        frame = tk.Frame(self.root, bg=BG_MAIN, padx=20, pady=8)
        frame.pack(fill="x")

        tk.Button(frame, text="⚡ Generate",
                  font=("Segoe UI", 11, "bold"),
                  bg=BTN_GEN, fg="#1e1e2e",
                  relief="flat", cursor="hand2",
                  padx=14, pady=8,
                  command=self.generate_password
        ).pack(side="left", padx=(0, 8))

        tk.Button(frame, text="📋 Copy",
                  font=("Segoe UI", 11, "bold"),
                  bg=BTN_COPY, fg="#1e1e2e",
                  relief="flat", cursor="hand2",
                  padx=14, pady=8,
                  command=self.copy_to_clipboard
        ).pack(side="left", padx=(0, 8))

        tk.Button(frame, text="🗑 Clear",
                  font=("Segoe UI", 11, "bold"),
                  bg=BTN_CLEAR, fg="#1e1e2e",
                  relief="flat", cursor="hand2",
                  padx=14, pady=8,
                  command=self.clear_output
        ).pack(side="left")


    def _build_history_section(self):
        """Small scrollable list of previously generated passwords."""
        frame = tk.Frame(self.root, bg=BG_PANEL, padx=16, pady=10)
        frame.pack(fill="both", expand=True, padx=20, pady=(0, 14))

        tk.Label(frame, text="🕘  Recent Passwords",
                 font=("Segoe UI", 10, "bold"),
                 bg=BG_PANEL, fg=FG_MUTED).pack(anchor="w", pady=(0, 4))

        scrollbar = tk.Scrollbar(frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        self.history_box = tk.Listbox(
            frame,
            font=("Courier New", 10),
            bg=BG_PANEL, fg=FG_MUTED,
            selectbackground=FG_ACCENT,
            selectforeground="#1e1e2e",
            relief="flat", bd=0,
            height=5,
            yscrollcommand=scrollbar.set,
        )
        self.history_box.pack(fill="both", expand=True)
        scrollbar.config(command=self.history_box.yview)

        # Clicking on history item to restore it
        self.history_box.bind("<Double-Button-1>", self._restore_from_history)


    # Helpers

    def _on_slider_move(self, val):
        """Update the length counter label as the slider moves."""
        self.length_label.config(text=str(val))


    def _evaluate_strength(self, password):
        """
        Returns (level 1-4, label, colour) based on length + complexity.
        Level 1 = Weak, 2 = Fair, 3 = Good, 4 = Strong
        """
        length  = len(password)
        has_up  = any(c.isupper()  for c in password)
        has_lo  = any(c.islower()  for c in password)
        has_dig = any(c.isdigit()  for c in password)
        has_sym = any(c in string.punctuation for c in password)

        variety = sum([has_up, has_lo, has_dig, has_sym])

        if length < 8 or variety <= 1:
            return 1, "Weak",   STR_WEAK
        elif length < 12 or variety == 2:
            return 2, "Fair",   STR_FAIR
        elif length < 16 or variety == 3:
            return 3, "Good",   STR_GOOD
        else:
            return 4, "Strong", STR_STRONG


    def _update_strength_bar(self, password):
        """Fill strength segments based on evaluated level."""
        level, label, colour = self._evaluate_strength(password)

        self.strength_label.config(text=label, fg=colour)

        for i, seg in enumerate(self.seg_bars):
            seg.config(bg=colour if i < level else BG_PANEL)


    # Main Actions

    def generate_password(self):
        """Build a character pool from selected options, then sample randomly."""

        # Building the pool
        pool = ""
        if self.use_upper.get():   pool += string.ascii_uppercase   # A-Z
        if self.use_lower.get():   pool += string.ascii_lowercase   # a-z
        if self.use_digits.get():  pool += string.digits            # 0-9
        if self.use_symbols.get(): pool += string.punctuation       # !@#...

        if not pool:
            messagebox.showwarning("No Options Selected",
                "Please select at least one character type.")
            return

        length = self.length_var.get()

        # Guarantee at least one char from each chosen type
        password_chars = []
        if self.use_upper.get():
            password_chars.append(random.choice(string.ascii_uppercase))
        if self.use_lower.get():
            password_chars.append(random.choice(string.ascii_lowercase))
        if self.use_digits.get():
            password_chars.append(random.choice(string.digits))
        if self.use_symbols.get():
            password_chars.append(random.choice(string.punctuation))

        # Filling the rest randomly from the full pool
        remaining = length - len(password_chars)
        password_chars += random.choices(pool, k=remaining)

        # Shuffling so guaranteed chars aren't always at the start
        random.shuffle(password_chars)
        password = "".join(password_chars)

        # Displaying
        self.password_var.set(password)
        self._update_strength_bar(password)

        # Adding it to history (max 20 entries)
        self.history_box.insert(0, password)   # newest at top
        if self.history_box.size() > 20:
            self.history_box.delete(20)


    def copy_to_clipboard(self):
        """Copy the displayed password to the system clipboard."""
        password = self.password_var.get()
        if not password:
            messagebox.showwarning("Nothing to Copy", "Generate a password first!")
            return
        try:
            pyperclip.copy(password)
            messagebox.showinfo("Copied! ✅", "Password copied to clipboard.")
        except Exception:
            # Fallback: use Tkinter's own clipboard
            self.root.clipboard_clear()
            self.root.clipboard_append(password)
            messagebox.showinfo("Copied! ✅",
                "Password copied.\n(Tip: install pyperclip for better clipboard support)")


    def clear_output(self):
        """Clear the password display and reset the strength bar."""
        self.password_var.set("")
        self.strength_label.config(text="—", fg=FG_MUTED)
        for seg in self.seg_bars:
            seg.config(bg=BG_PANEL)


    def _restore_from_history(self, event):
        """Double-click a history entry to load it back into the display."""
        selection = self.history_box.curselection()
        if selection:
            pwd = self.history_box.get(selection[0])
            self.password_var.set(pwd)
            self._update_strength_bar(pwd)


# Run the App
if __name__ == "__main__":
    root = tk.Tk()
    app  = PasswordGenerator(root)
    root.mainloop()
