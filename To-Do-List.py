# ============================================================
#  TASK 1 — TO-DO LIST APPLICATION  (Tkinter)
# ============================================================

import tkinter as tk
from tkinter import messagebox, font

# Color Palette (changing these to restyle the whole app)
BG_MAIN   = "#1e1e2e"   # dark background
BG_PANEL  = "#2a2a3e"   # slightly lighter panel
BG_ENTRY  = "#313145"   # input field background
FG_WHITE  = "#cdd6f4"   # main text
FG_ACCENT = "#89b4fa"   # blue accent
FG_DONE   = "#6c7086"   # struck-through / completed text
BTN_ADD   = "#a6e3a1"   # green  – Add button
BTN_DONE  = "#89b4fa"   # blue   – Mark Done
BTN_DEL   = "#f38ba8"   # red    – Delete button
BTN_CLR   = "#fab387"   # orange – Clear All


#  CLASS: ToDoApp
#  Wraping the entire application inside one class so all widgets
#  and helper methods stay neatly organised.
class ToDoApp:

    def __init__(self, root):
        self.root = root
        self.root.title("✅  To-Do List")
        self.root.geometry("520x620")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_MAIN)

        # Internal data
        # Each task is stored as a dict:
        #   { "text": str, "done": bool }
        self.tasks = []

        # Build the UI
        self._build_header()
        self._build_input_area()
        self._build_task_list()
        self._build_buttons()
        self._build_status_bar()


    #  Ui Builders

    def _build_header(self):
        """Top title banner."""
        header = tk.Frame(self.root, bg=BG_PANEL, pady=14)
        header.pack(fill="x")

        tk.Label(
            header,
            text="📋  My To-Do List",
            font=("Candara", 22, "bold"),
            bg=BG_PANEL,
            fg=FG_ACCENT,
        ).pack()

        tk.Label(
            header,
            text="Stay organised. One task at a time.",
            font=("Candara", 10),
            bg=BG_PANEL,
            fg=FG_DONE,
        ).pack()


    def _build_input_area(self):
        """Text entry + Add button row."""
        frame = tk.Frame(self.root, bg=BG_MAIN, pady=14, padx=16)
        frame.pack(fill="x")

        tk.Label(
            frame,
            text="New task:",
            font=("Candara", 11),
            bg=BG_MAIN,
            fg=FG_WHITE,
        ).pack(anchor="w")

        input_row = tk.Frame(frame, bg=BG_MAIN)
        input_row.pack(fill="x", pady=(4, 0))

        # Entry field
        self.task_entry = tk.Entry(
            input_row,
            font=("Candara", 12),
            bg=BG_ENTRY,
            fg=FG_WHITE,
            insertbackground=FG_WHITE,   # cursor colour
            relief="flat",
            bd=6,
        )
        self.task_entry.pack(side="left", fill="x", expand=True)
        # Pressing Enter also adds a task
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        # Adding a button to add
        tk.Button(
            input_row,
            text="  + Add  ",
            font=("Candara", 11, "bold"),
            bg=BTN_ADD,
            fg="#1e1e2e",
            relief="flat",
            cursor="hand2",
            command=self.add_task,
        ).pack(side="left", padx=(8, 0))


    def _build_task_list(self):
        """Scrollable listbox that shows all tasks."""
        frame = tk.Frame(self.root, bg=BG_MAIN, padx=16)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="Tasks",
            font=("Candara", 11, "bold"),
            bg=BG_MAIN,
            fg=FG_ACCENT,
        ).pack(anchor="w", pady=(0, 4))

        # Placing container for Listbox + Scrollbar
        list_frame = tk.Frame(frame, bg=BG_PANEL, bd=0)
        list_frame.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(list_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        self.listbox = tk.Listbox(
            list_frame,
            font=("Candara", 12),
            bg=BG_PANEL,
            fg=FG_WHITE,
            selectbackground=FG_ACCENT,
            selectforeground="#1e1e2e",
            relief="flat",
            bd=8,
            activestyle="none",
            yscrollcommand=scrollbar.set,
        )
        self.listbox.pack(fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)

        # Double-clicking to mark done quickly
        self.listbox.bind("<Double-Button-1>", lambda e: self.mark_done())


    def _build_buttons(self):
        """Row of action buttons below the list."""
        frame = tk.Frame(self.root, bg=BG_MAIN, pady=10, padx=16)
        frame.pack(fill="x")

        btn_specs = [
            ("✔ Mark Done",  BTN_DONE, self.mark_done),
            ("✎ Update",     FG_ACCENT, self.update_task),
            ("✖ Delete",     BTN_DEL,  self.delete_task),
            ("⬛ Clear All", BTN_CLR,  self.clear_all),
        ]

        for (label, colour, cmd) in btn_specs:
            tk.Button(
                frame,
                text=label,
                font=("Candara", 10, "bold"),
                bg=colour,
                fg="#1e1e2e",
                relief="flat",
                cursor="hand2",
                padx=10,
                pady=6,
                command=cmd,
            ).pack(side="left", padx=(0, 8))


    def _build_status_bar(self):
        """Footer showing task count."""
        self.status_var = tk.StringVar(value="No tasks yet.")
        tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Candara", 9),
            bg=BG_PANEL,
            fg=FG_DONE,
            pady=6,
        ).pack(fill="x", side="bottom")


    # Helper Methods

    def _refresh_listbox(self):
        """Clear the Listbox and re-render every task from self.tasks."""
        self.listbox.delete(0, "end")   # remove all displayed items

        for task in self.tasks:
            display = ("✔  " if task["done"] else "○  ") + task["text"]
            self.listbox.insert("end", display)

            # Grey-out completed tasks
            idx = self.listbox.size() - 1
            colour = FG_DONE if task["done"] else FG_WHITE
            self.listbox.itemconfig(idx, fg=colour)

        # Update footer
        total     = len(self.tasks)
        completed = sum(1 for t in self.tasks if t["done"])
        self.status_var.set(f"{completed} / {total} tasks completed")


    def _selected_index(self):
        """Return the index of the currently selected listbox item, or None."""
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a task first.")
            return None
        return selection[0]


    #  Task Operations


    def add_task(self):
        """Read the entry field and append a new task."""
        text = self.task_entry.get().strip()

        if not text:
            messagebox.showwarning("Empty Task", "Please type something before adding.")
            return

        self.tasks.append({"text": text, "done": False})
        self.task_entry.delete(0, "end")   # clear the entry field
        self._refresh_listbox()


    def mark_done(self):
        """Toggle the 'done' state of the selected task."""
        idx = self._selected_index()
        if idx is None:
            return

        # Toggle: if done → undone, if undone → done
        self.tasks[idx]["done"] = not self.tasks[idx]["done"]
        self._refresh_listbox()

        # Keep the same item selected after refresh
        self.listbox.selection_set(idx)


    def update_task(self):
        """Replace the selected task's text with whatever is in the entry field."""
        idx = self._selected_index()
        if idx is None:
            return

        new_text = self.task_entry.get().strip()
        if not new_text:
            messagebox.showwarning("Empty Input", "Type the updated task text first.")
            return

        self.tasks[idx]["text"] = new_text
        self.task_entry.delete(0, "end")
        self._refresh_listbox()
        self.listbox.selection_set(idx)


    def delete_task(self):
        """Remove the selected task after confirmation."""
        idx = self._selected_index()
        if idx is None:
            return

        task_text = self.tasks[idx]["text"]
        confirm = messagebox.askyesno(
            "Delete Task",
            f'Delete "{task_text}"?'
        )
        if confirm:
            self.tasks.pop(idx)
            self._refresh_listbox()


    def clear_all(self):
        """Delete every task after confirmation."""
        if not self.tasks:
            messagebox.showinfo("Nothing Here", "The list is already empty!")
            return

        confirm = messagebox.askyesno(
            "Clear All",
            "This will delete ALL tasks. Are you sure?"
        )
        if confirm:
            self.tasks.clear()
            self._refresh_listbox()


# Run the App
if __name__ == "__main__":
    root = tk.Tk()
    app  = ToDoApp(root)
    root.mainloop()          # keeps the window open and responsive
