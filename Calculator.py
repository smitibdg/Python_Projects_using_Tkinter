# ============================================================
#  TASK 2 — CALCULATOR APPLICATION  (Tkinter)
# ============================================================

import tkinter as tk
from tkinter import messagebox

# Color Palette
BG_MAIN    = "#1e1e2e"   # dark background
BG_DISPLAY = "#181825"   # display screen background
FG_WHITE   = "#cdd6f4"   # main text
FG_ACCENT  = "#89b4fa"   # blue accent
FG_EXPR    = "#6c7086"   # smaller expression text

BTN_NUM    = "#313145"   # number buttons
BTN_OP     = "#45475a"   # operator buttons  ( + - * / )
BTN_SPEC   = "#585b70"   # special buttons   ( C, +/-, % )
BTN_EQ     = "#89b4fa"   # equals button     (blue)
BTN_HOVER  = "#494d64"   # hover highlight


# CLASS: Calculator
class Calculator:

    def __init__(self, root):
        self.root = root
        self.root.title("🧮  Calculator")
        self.root.geometry("360x580")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_MAIN)

        # State Variables
        self.expression   = ""   # full expression being built  e.g. "12+5"
        self.display_text = tk.StringVar(value="0")   # big number shown
        self.expr_text    = tk.StringVar(value="")    # small expression shown above

        self._build_display()
        self._build_buttons()

        # Keyboard support
        self.root.bind("<Key>", self._on_key)


    # UI Builders
    def _build_display(self):
        """The screen area at the top showing the expression and result."""
        display_frame = tk.Frame(self.root, bg=BG_DISPLAY, pady=18, padx=18)
        display_frame.pack(fill="x")

        # Small expression line  (e.g. "12 + 5 =")
        tk.Label(
            display_frame,
            textvariable=self.expr_text,
            font=("Candara", 13),
            bg=BG_DISPLAY,
            fg=FG_EXPR,
            anchor="e",
        ).pack(fill="x")

        # Big current number
        tk.Label(
            display_frame,
            textvariable=self.display_text,
            font=("Candara", 40, "bold"),
            bg=BG_DISPLAY,
            fg=FG_WHITE,
            anchor="e",
        ).pack(fill="x")


    def _build_buttons(self):
        """
        Button grid layout:
        Row 0:  C    +/-   %    ÷
        Row 1:  7    8     9    ×
        Row 2:  4    5     6    −
        Row 3:  1    2     3    +
        Row 4:  0(wide)    .    =
        """
        btn_frame = tk.Frame(self.root, bg=BG_MAIN, padx=12, pady=12)
        btn_frame.pack(fill="both", expand=True)

        # Each tuple: (label, bg_colour, command, column, row, colspan)
        buttons = [
            # Row 0 — special
            ("C",   BTN_SPEC, self.clear,           0, 0, 1),
            ("+/-", BTN_SPEC, self.toggle_sign,     1, 0, 1),
            ("%",   BTN_SPEC, self.percent,          2, 0, 1),
            ("÷",   BTN_OP,   lambda: self.op("/"),  3, 0, 1),

            # Row 1
            ("7", BTN_NUM, lambda: self.digit("7"), 0, 1, 1),
            ("8", BTN_NUM, lambda: self.digit("8"), 1, 1, 1),
            ("9", BTN_NUM, lambda: self.digit("9"), 2, 1, 1),
            ("×", BTN_OP,  lambda: self.op("*"),    3, 1, 1),

            # Row 2
            ("4", BTN_NUM, lambda: self.digit("4"), 0, 2, 1),
            ("5", BTN_NUM, lambda: self.digit("5"), 1, 2, 1),
            ("6", BTN_NUM, lambda: self.digit("6"), 2, 2, 1),
            ("−", BTN_OP,  lambda: self.op("-"),    3, 2, 1),

            # Row 3
            ("1", BTN_NUM, lambda: self.digit("1"), 0, 3, 1),
            ("2", BTN_NUM, lambda: self.digit("2"), 1, 3, 1),
            ("3", BTN_NUM, lambda: self.digit("3"), 2, 3, 1),
            ("+", BTN_OP,  lambda: self.op("+"),    3, 3, 1),

            # Row 4
            ("0", BTN_NUM, lambda: self.digit("0"), 0, 4, 2),  # spans 2 cols
            (".", BTN_NUM, self.decimal,             2, 4, 1),
            ("=", BTN_EQ,  self.equals,              3, 4, 1),
        ]

        for (label, colour, cmd, col, row, span) in buttons:
            btn = tk.Button(
                btn_frame,
                text=label,
                font=("Candara", 18, "bold"),
                bg=colour,
                fg=FG_WHITE,
                activebackground=BTN_HOVER,
                activeforeground=FG_WHITE,
                relief="flat",
                bd=0,
                cursor="hand2",
                command=cmd,
            )
            btn.grid(
                row=row, column=col,
                columnspan=span,
                sticky="nsew",
                padx=5, pady=5,
                ipady=18,          # vertical padding inside button
            )

            # Making "=" button blue text
            if label == "=":
                btn.configure(fg="#1e1e2e")

        # Making all rows and columns expand equally
        for i in range(5):
            btn_frame.rowconfigure(i, weight=1)
        for i in range(4):
            btn_frame.columnconfigure(i, weight=1)


    # Internal Helpers

    def _update_display(self, value):
        """Show `value` on the big display. Trim long decimals."""
        text = str(value)

        # If result is a whole number stored as float (e.g. 6.0), show "6"
        if text.endswith(".0"):
            text = text[:-2]

        # Limit display length
        if len(text) > 12:
            text = f"{float(text):.6e}"   # scientific notation

        self.display_text.set(text)


    # Button Actions

    def digit(self, d):
        """Append a digit character to the current expression."""
        # If expression starts fresh after '=', replace display
        if self.expression.endswith("="):
            self.expression = ""

        self.expression += d

        # Showing only the last number being typed
        # (everything after the last operator)
        for op in ("+", "-", "*", "/"):
            parts = self.expression.split(op)
            last  = parts[-1]

        # Displaying the last typed segment
        self._update_display(self.expression.split("+")[-1]
                             .split("-")[-1]
                             .split("*")[-1]
                             .split("/")[-1] or "0")


    def op(self, operator):
        """Append an operator to the expression."""
        if not self.expression:
            return

        # Preventing double operators
        if self.expression and self.expression[-1] in "+-*/":
            self.expression = self.expression[:-1]

        # If previous action was '=', continue from result
        if self.expression.endswith("="):
            self.expression = self.display_text.get()

        self.expression  += operator
        op_display = {"+" : "+", "-" : "−", "*" : "×", "/" : "÷"}
        self.expr_text.set(self.expression.replace(operator, f" {op_display[operator]} "))
        self.display_text.set("0")


    def equals(self):
        """Evaluate the full expression and show the result."""
        if not self.expression or self.expression.endswith("="):
            return

        try:
            # Showing the expression above
            expr_display = (self.expression
                            .replace("*", " × ")
                            .replace("/", " ÷ ")
                            .replace("+", " + ")
                            .replace("-", " − "))
            self.expr_text.set(expr_display + " =")

            result = eval(self.expression)      # evaluate  e.g. eval("12+5") → 17

            # Guard: division by zero
            self._update_display(result)
            self.expression = str(result) + "="  # mark as 'just evaluated'

        except ZeroDivisionError:
            self.display_text.set("Error")
            self.expr_text.set("÷ 0 is undefined")
            self.expression = ""

        except Exception:
            self.display_text.set("Error")
            self.expression = ""


    def clear(self):
        """Reset everything."""
        self.expression = ""
        self.display_text.set("0")
        self.expr_text.set("")


    def toggle_sign(self):
        """Flip the sign of the current displayed number."""
        current = self.display_text.get()
        if current in ("0", "Error"):
            return

        if current.startswith("-"):
            new_val = current[1:]   # remove minus
        else:
            new_val = "-" + current

        # Patching the expression too
        self.expression = self.expression[:-len(current)] + new_val
        self.display_text.set(new_val)


    def percent(self):
        """Divide the current number by 100."""
        try:
            current = float(self.display_text.get())
            result  = current / 100
            self._update_display(result)
            # Patching expression
            self.expression = str(result)
        except ValueError:
            pass


    def decimal(self):
        """Add a decimal point if not already present in the current number."""
        # Finding the last number segment in the expression
        for op in "+-*/":
            parts = self.expression.split(op)
        last_num = (self.expression.split("+")[-1]
                                   .split("-")[-1]
                                   .split("*")[-1]
                                   .split("/")[-1])

        if "." in last_num:
            return  # already has a decimal

        if not last_num:
            self.expression += "0"

        self.expression += "."
        self.display_text.set(self.display_text.get() + ".")


    # Keyboard Support

    def _on_key(self, event):
        """Map physical keyboard keys to calculator actions."""
        key = event.char
        if key in "0123456789":
            self.digit(key)
        elif key == "+":
            self.op("+")
        elif key == "-":
            self.op("-")
        elif key == "*":
            self.op("*")
        elif key == "/":
            self.op("/")
        elif key in ("=", "\r"):    # Enter or =
            self.equals()
        elif key == ".":
            self.decimal()
        elif key in ("\x08", "c", "C"):   # Backspace or C
            self.clear()


# Run the App
if __name__ == "__main__":
    root = tk.Tk()
    app  = Calculator(root)
    root.mainloop()
