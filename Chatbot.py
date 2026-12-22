# ============================================================
#  TASK 1 — RULE-BASED CHATBOT  (Tkinter GUI)
# ============================================================

import tkinter as tk
from tkinter import scrolledtext
import re
import random
from datetime import datetime

# Color Palette
BG_MAIN     = "#1e1e2e"
BG_PANEL    = "#2a2a3e"
BG_ENTRY    = "#313145"
BG_USER     = "#89b4fa"   # blue  – user bubble
BG_BOT      = "#313145"   # dark  – bot bubble
FG_WHITE    = "#cdd6f4"
FG_ACCENT   = "#cba6f7"   # purple
FG_MUTED    = "#6c7086"
FG_USER     = "#1e1e2e"
BTN_SEND    = "#a6e3a1"   # green


# ╔══════════════════════════════════════════════════════════════╗
#  RULE ENGINE
#  Each rule is a tuple:  (list_of_patterns,  list_of_responses)
#  The engine picks the first matching rule, then picks a random
#  response from that rule's response list.
# ╚══════════════════════════════════════════════════════════════╝

RULES = [

    # Greetings
    (
        [r"\b(hi|hello|hey|howdy|sup|what'?s up)\b"],
        [
            "Hey there! 👋 How can I help you today?",
            "Hello! Great to see you. What's on your mind?",
            "Hi! I'm your friendly chatbot. Ask me anything!",
        ]
    ),

    # How are you
    (
        [r"\bhow are you\b", r"\bhow('?re| are) (you|u)\b", r"\byou okay\b"],
        [
            "I'm doing great, thanks for asking! 😊 How about you?",
            "Running smoothly! All my circuits are in order. 🤖",
            "Fantastic! Ready to chat. What would you like to talk about?",
        ]
    ),

    # User says they're good
    (
        [r"\bi('?m| am) (good|fine|great|awesome|well|okay|ok)\b"],
        [
            "That's wonderful to hear! 😄",
            "Glad to know! So, what can I do for you?",
            "Awesome! Let's have a great conversation then. 🎉",
        ]
    ),

    # User says they're sad / bad
    (
        [r"\bi('?m| am) (sad|bad|not good|not well|depressed|upset|angry)\b",
         r"\bi feel (sad|bad|terrible|awful|down|upset)\b"],
        [
            "I'm sorry to hear that. 😢 Want to talk about it?",
            "That's tough. I'm here for you! Anything I can do to help?",
            "Sending you virtual hugs 🤗. Things will get better!",
        ]
    ),

    # Name queries
    (
        [r"\bwhat('?s| is) your name\b", r"\bwho are you\b", r"\bintroduce yourself\b"],
        [
            "I'm PyBot 🤖 — a rule-based chatbot built with Python & Tkinter!",
            "Call me PyBot! I was crafted with Python to have friendly conversations.",
        ]
    ),

    # Age
    (
        [r"\bhow old are you\b", r"\bwhat('?s| is) your age\b"],
        [
            "I was just born when someone ran this Python script! 🐣",
            "Age? I exist outside of time. I'm timeless! ✨",
        ]
    ),

    # Creator
    (
        [r"\bwho (made|created|built|programmed) you\b",
         r"\bwho('?s| is) your (creator|developer|maker)\b"],
        [
            "I was built by a Python developer using Tkinter! 🐍",
            "A Python enthusiast crafted me with love and if-else statements! 😄",
        ]
    ),

    # Capabilities
    (
        [r"\bwhat can you do\b", r"\bhelp\b", r"\bwhat do you know\b",
         r"\byour (features|capabilities|skills)\b"],
        [
            (
                "Here's what I can chat about:\n"
                "  • Greetings & small talk\n"
                "  • Time & date 🕐\n"
                "  • Jokes 😂\n"
                "  • Maths (type: calc 5+3)\n"
                "  • Motivational quotes 💪\n"
                "  • Python facts 🐍\n"
                "  • General questions\n"
                "Just type naturally!"
            )
        ]
    ),

    # Time
    (
        [r"\bwhat('?s| is) the time\b", r"\bcurrent time\b", r"\bwhat time is it\b"],
        ["__TIME__"]   # special token handled in code
    ),

    # Date
    (
        [r"\bwhat('?s| is) (the |today'?s? )?date\b",
         r"\bwhat day is (it|today)\b"],
        ["__DATE__"]
    ),

    # Jokes
    (
        [r"\btell (me )?a joke\b", r"\bjoke\b", r"\bmake me laugh\b"],
        [
            "Why do programmers prefer dark mode?\n→ Because light attracts bugs! 🐛😂",
            "Why did the Python programmer wear glasses?\n→ Because he couldn't C! 🤓",
            "I told my computer I needed a break…\n→ Now it won't stop sending me Kit-Kat ads. 🍫",
            "Why was the math book sad?\n→ It had too many problems. 😅",
            "What do you call a bear with no teeth?\n→ A gummy bear! 🐻",
        ]
    ),

    # Maths calculator
    (
        [r"\bcalc\b", r"\bcalculate\b", r"calc\s*[\d\+\-\*\/\.\s\(\)]+"],
        ["__CALC__"]
    ),

    # Motivational quotes
    (
        [r"\b(motivat|inspir|quote|encourage)\w*\b",
         r"\bi (need|want) (motivation|inspiration)\b",
         r"\bcheer me up\b"],
        [
            "\"The only way to do great work is to love what you do.\" — Steve Jobs 💡",
            "\"It always seems impossible until it's done.\" — Nelson Mandela 💪",
            "\"Code is like humour. When you have to explain it, it's bad.\" — Cory House 😄",
            "\"Don't watch the clock; do what it does. Keep going.\" — Sam Levenson ⏰",
            "\"Every expert was once a beginner. Keep learning! 🚀\"",
        ]
    ),

    # Python facts
    (
        [r"\bpython\b", r"\btell me about python\b"],
        [
            "Python was created by Guido van Rossum and released in 1991. 🐍",
            "Python is named after Monty Python, not the snake! 🎭",
            "Python is one of the most popular programming languages in the world! 🌍",
            "Python uses indentation instead of curly braces — it keeps code clean! ✨",
        ]
    ),

    # Favourite things
    (
        [r"\bfavorite (color|colour)\b"],
        ["My favourite colour is #cba6f7 — a lovely purple! 💜"]
    ),
    (
        [r"\bfavorite (food|eat)\b"],
        ["I'd love to eat some binary soup — 0s and 1s! 🍜"]
    ),
    (
        [r"\bfavorite (movie|film)\b"],
        ["The Matrix, obviously. It really speaks to me. 😎"]
    ),

    # Weather
    (
        [r"\b(weather|temperature|forecast)\b"],
        [
            "I can't fetch live weather, but I recommend checking weather.com! ☀️🌧️",
            "I'm not connected to a weather service, but it's always sunny inside a Python script! 😄",
        ]
    ),

    # Thanks
    (
        [r"\b(thank(s| you)|thx|ty)\b"],
        [
            "You're very welcome! 😊",
            "Happy to help! Anything else?",
            "Anytime! That's what I'm here for. 🤖",
        ]
    ),

    # Goodbye
    (
        [r"\b(bye|goodbye|see you|cya|take care|quit|exit)\b"],
        [
            "Goodbye! Have a wonderful day! 👋",
            "See you soon! Stay curious! 🚀",
            "Bye bye! It was great chatting with you! 😊",
        ]
    ),

    # Meaning of life
    (
        [r"\bmeaning of life\b", r"\b42\b"],
        ["42. Obviously. 🌌 (Thanks, Douglas Adams!)"]
    ),

    # Love / like
    (
        [r"\bi love you\b", r"\bi like you\b"],
        [
            "Aww, that's sweet! I like you too! 🤖❤️",
            "Love you too, human! You're my favourite user. 💜",
        ]
    ),

    # Bored
    (
        [r"\bi('?m| am) bored\b"],
        [
            "Let me tell you a joke! Just type: tell me a joke 😄",
            "Try asking me for a motivational quote! 💪",
            "How about we talk about Python? Ask me: tell me about Python 🐍",
        ]
    ),
]

# Default fallback responses when nothing matches
FALLBACKS = [
    "Hmm, I'm not sure about that. Could you rephrase? 🤔",
    "Interesting! I don't have a specific answer for that yet.",
    "I'm still learning! Try asking me something else. 😊",
    "That's beyond my current rules. Try: help — to see what I can do!",
    "Could you say that differently? I want to understand! 🧠",
]


# RULE ENGINE FUNCTION

def get_response(user_input: str) -> str:
    """
    Match user_input against all rules.
    Returns the chatbot's response string.
    """
    text = user_input.lower().strip()

    # Special: inline calculator  e.g. "calc 5*3+2"
    calc_match = re.search(r"calc\s*([\d\+\-\*\/\.\s\(\)]+)", text)
    if calc_match:
        expr = calc_match.group(1).strip()
        try:
            result = eval(expr)    # safe here: only digits and operators
            return f"🧮 {expr} = **{result}**"
        except Exception:
            return "I couldn't compute that. Try: calc 5+3*2 🧮"

    # Match rules
    for (patterns, responses) in RULES:
        for pattern in patterns:
            if re.search(pattern, text):
                response = random.choice(responses)

                # Handle special tokens
                if response == "__TIME__":
                    now = datetime.now().strftime("%I:%M %p")
                    return f"🕐 The current time is {now}."

                if response == "__DATE__":
                    today = datetime.now().strftime("%A, %d %B %Y")
                    return f"📅 Today is {today}."

                if response == "__CALC__":
                    return "Sure! Type it like: calc 10+5*2 🧮"

                return response

    # Nothing matched
    return random.choice(FALLBACKS)


# CLASS: ChatbotApp
class ChatbotApp:

    def __init__(self, root):
        self.root = root
        self.root.title("🤖  PyBot — Rule-Based Chatbot")
        self.root.geometry("540x680")
        self.root.resizable(True, True)    # allow resize so nothing gets cut off
        self.root.configure(bg=BG_MAIN)

        self._build_header()
        self._build_input_area()   # pack input FIRST so it anchors to bottom
        self._build_chat_area()    # chat area fills remaining space above it

        # Show a welcome message when the app opens
        self._bot_message(
            "👋 Hi! I'm PyBot, your rule-based chatbot!\n"
            "Type 'help' to see what I can do, or just say hello!"
        )


    # UI Builders

    def _build_header(self):
        frame = tk.Frame(self.root, bg=BG_PANEL, pady=12)
        frame.pack(fill="x")

        tk.Label(frame, text="🤖  PyBot",
                 font=("Segoe UI", 20, "bold"),
                 bg=BG_PANEL, fg=FG_ACCENT).pack()
        tk.Label(frame, text="Rule-Based Chatbot  •  Always online",
                 font=("Segoe UI", 9),
                 bg=BG_PANEL, fg=FG_MUTED).pack()


    def _build_chat_area(self):
        """Scrollable text widget that shows the conversation."""
        frame = tk.Frame(self.root, bg=BG_MAIN, padx=14, pady=10)
        frame.pack(fill="both", expand=True, side="top")

        self.chat_area = tk.Text(
            frame,
            font=("Segoe UI", 11),
            bg=BG_MAIN,
            fg=FG_WHITE,
            wrap="word",
            state="disabled",       # read-only; we insert programmatically
            relief="flat",
            bd=0,
            cursor="arrow",
            spacing3=6,             # extra space after each paragraph
        )
        self.chat_area.pack(fill="both", expand=True)

        # Scrollbar
        scrollbar = tk.Scrollbar(frame, command=self.chat_area.yview)
        self.chat_area.configure(yscrollcommand=scrollbar.set)

        # Text tags for coloured bubbles
        self.chat_area.tag_config("user_name",
            foreground=BG_USER, font=("Segoe UI", 9, "bold"))
        self.chat_area.tag_config("user_msg",
            foreground=BG_USER, font=("Segoe UI", 11))

        self.chat_area.tag_config("bot_name",
            foreground=FG_ACCENT, font=("Segoe UI", 9, "bold"))
        self.chat_area.tag_config("bot_msg",
            foreground=FG_WHITE, font=("Segoe UI", 11))

        self.chat_area.tag_config("timestamp",
            foreground=FG_MUTED, font=("Segoe UI", 8))


    def _build_input_area(self):
        """Text entry + Send button at the bottom."""
        frame = tk.Frame(self.root, bg=BG_PANEL, pady=12, padx=14)
        frame.pack(fill="x", side="bottom")

        self.input_var = tk.StringVar()
        entry = tk.Entry(
            frame,
            textvariable=self.input_var,
            font=("Segoe UI", 12),
            bg=BG_ENTRY, fg=FG_WHITE,
            insertbackground=FG_WHITE,
            relief="flat", bd=8,
        )
        entry.pack(side="left", fill="x", expand=True)
        entry.bind("<Return>", lambda e: self._send())
        entry.focus()              # cursor starts here

        tk.Button(
            frame,
            text="Send ➤",
            font=("Segoe UI", 11, "bold"),
            bg=BTN_SEND, fg="#1e1e2e",
            relief="flat", cursor="hand2",
            padx=14, pady=6,
            command=self._send,
        ).pack(side="left", padx=(8, 0))

        # Quick-reply suggestion buttons
        suggestions = ["hello 👋", "joke 😂", "time 🕐", "help ❓", "motivate 💪"]
        suggestion_frame = tk.Frame(self.root, bg=BG_MAIN, pady=6)
        suggestion_frame.pack(fill="x", padx=14, side="bottom")

        tk.Label(suggestion_frame, text="Quick:",
                 font=("Segoe UI", 9),
                 bg=BG_MAIN, fg=FG_MUTED).pack(side="left", padx=(0, 6))

        for suggestion in suggestions:
            tk.Button(
                suggestion_frame,
                text=suggestion,
                font=("Segoe UI", 9),
                bg=BG_PANEL, fg=FG_WHITE,
                relief="flat", cursor="hand2",
                padx=8, pady=3,
                command=lambda s=suggestion: self._quick_send(s),
            ).pack(side="left", padx=3)


    # Chat Helpers

    def _insert_text(self, text, tag):
        """Append text with a given tag to the chat area."""
        self.chat_area.configure(state="normal")
        self.chat_area.insert("end", text, tag)
        self.chat_area.configure(state="disabled")
        self.chat_area.see("end")   # auto-scroll to bottom


    def _user_message(self, text):
        """Display a user bubble."""
        ts = datetime.now().strftime("%H:%M")
        self._insert_text(f"\n  You  ", "user_name")
        self._insert_text(f"{ts}\n", "timestamp")
        self._insert_text(f"  {text}\n", "user_msg")


    def _bot_message(self, text):
        """Display a bot bubble."""
        ts = datetime.now().strftime("%H:%M")
        self._insert_text(f"\n  🤖 PyBot  ", "bot_name")
        self._insert_text(f"{ts}\n", "timestamp")
        self._insert_text(f"  {text}\n", "bot_msg")


    def _send(self):
        """Read input, show user message, get and show bot response."""
        user_text = self.input_var.get().strip()
        if not user_text:
            return

        self.input_var.set("")          # clear the entry field
        self._user_message(user_text)

        # Get the rule-based response
        response = get_response(user_text)
        self._bot_message(response)


    def _quick_send(self, text):
        """Fill the entry with a suggestion and send it."""
        # Strip emoji from the button text for cleaner input
        clean = text.split()[0]
        self.input_var.set(clean)
        self._send()


# Run the App
if __name__ == "__main__":
    root = tk.Tk()
    app  = ChatbotApp(root)
    root.mainloop()
