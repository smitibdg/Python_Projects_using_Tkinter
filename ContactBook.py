# ============================================================
#  TASK 4 — CONTACT BOOK APPLICATION  (Tkinter)
# ============================================================

import tkinter as tk
from tkinter import messagebox, ttk
import json
import os

# Saving contacts to a local JSON file so they persist
# between runs of the app.
DATA_FILE = "contacts.json"

# Color Palette
BG_MAIN   = "#1e1e2e"
BG_PANEL  = "#2a2a3e"
BG_ENTRY  = "#313145"
BG_TABLE  = "#181825"
FG_WHITE  = "#cdd6f4"
FG_ACCENT = "#94e2d5"   # teal accent
FG_MUTED  = "#6c7086"
BTN_ADD   = "#a6e3a1"   # green
BTN_UPD   = "#89b4fa"   # blue
BTN_DEL   = "#f38ba8"   # red
BTN_CLR   = "#fab387"   # orange
BTN_SRCH  = "#f9e2af"   # yellow


# CLASS: ContactBook
class ContactBook:

    def __init__(self, root):
        self.root = root
        self.root.title("📒  Contact Book")
        self.root.geometry("780x640")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_MAIN)

        # Loading saved contacts from disk
        self.contacts = self._load_contacts()   # list of dicts

        self._build_header()
        self._build_left_panel()    # form + buttons
        self._build_right_panel()   # table + search
        self._refresh_table()

        # When a row in the table is clicked, fill the form
        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)


    # Data Persistence (JSON file)

    def _load_contacts(self):
        """Read contacts from JSON file. Return empty list if file missing."""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_contacts(self):
        """Write current contacts list to JSON file."""
        with open(DATA_FILE, "w") as f:
            json.dump(self.contacts, f, indent=2)


    # UI Builders

    def _build_header(self):
        frame = tk.Frame(self.root, bg=BG_PANEL, pady=12)
        frame.pack(fill="x")

        tk.Label(frame, text="📒  Contact Book",
                 font=("Candara", 20, "bold"),
                 bg=BG_PANEL, fg=FG_ACCENT).pack()
        tk.Label(frame, text="Store, search, and manage all your contacts.",
                 font=("Candara", 10),
                 bg=BG_PANEL, fg=FG_MUTED).pack()


    def _build_left_panel(self):
        """Form fields + action buttons on the left side."""
        self.left = tk.Frame(self.root, bg=BG_MAIN, padx=16, pady=14, width=280)
        self.left.pack(side="left", fill="y")
        self.left.pack_propagate(False)

        tk.Label(self.left, text="Contact Details",
                 font=("Candara", 12, "bold"),
                 bg=BG_MAIN, fg=FG_WHITE).pack(anchor="w", pady=(0, 10))

        # Form fields
        fields = [
            ("👤  Name",        "name"),
            ("📞  Phone",       "phone"),
            ("📧  Email",       "email"),
            ("🏠  Address",     "address"),
        ]

        self.form_vars = {}   # field_key → StringVar

        for (label_text, key) in fields:
            tk.Label(self.left, text=label_text,
                     font=("Candara", 10),
                     bg=BG_MAIN, fg=FG_MUTED).pack(anchor="w", pady=(6, 2))

            var = tk.StringVar()
            self.form_vars[key] = var

            tk.Entry(self.left,
                     textvariable=var,
                     font=("Candara", 11),
                     bg=BG_ENTRY, fg=FG_WHITE,
                     insertbackground=FG_WHITE,
                     relief="flat", bd=6
            ).pack(fill="x")

        # Buttons
        tk.Frame(self.left, bg=FG_MUTED, height=1).pack(fill="x", pady=14)

        buttons = [
            ("➕  Add Contact",    BTN_ADD, self.add_contact),
            ("✏️  Update Contact", BTN_UPD, self.update_contact),
            ("🗑️  Delete Contact", BTN_DEL, self.delete_contact),
            ("✖   Clear Form",    BTN_CLR, self.clear_form),
        ]

        for (label, colour, cmd) in buttons:
            tk.Button(self.left,
                      text=label,
                      font=("Candara", 10, "bold"),
                      bg=colour, fg="#1e1e2e",
                      relief="flat", cursor="hand2",
                      pady=7,
                      command=cmd
            ).pack(fill="x", pady=3)


    def _build_right_panel(self):
        """Search bar + contact table on the right side."""
        self.right = tk.Frame(self.root, bg=BG_MAIN, padx=16, pady=14)
        self.right.pack(side="left", fill="both", expand=True)

        # Searching row
        search_row = tk.Frame(self.right, bg=BG_MAIN)
        search_row.pack(fill="x", pady=(0, 10))

        tk.Label(search_row, text="🔍",
                 font=("Candara", 13),
                 bg=BG_MAIN, fg=FG_MUTED).pack(side="left")

        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self._refresh_table())   # live search

        tk.Entry(search_row,
                 textvariable=self.search_var,
                 font=("Candara", 11),
                 bg=BG_ENTRY, fg=FG_WHITE,
                 insertbackground=FG_WHITE,
                 relief="flat", bd=6
        ).pack(side="left", fill="x", expand=True, padx=(6, 0))

        # Contact count label
        self.count_var = tk.StringVar()
        tk.Label(self.right,
                 textvariable=self.count_var,
                 font=("Candara", 9),
                 bg=BG_MAIN, fg=FG_MUTED
        ).pack(anchor="e")

        # Treeview (table)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview",
                         background=BG_TABLE,
                         foreground=FG_WHITE,
                         fieldbackground=BG_TABLE,
                         rowheight=28,
                         font=("Candara", 10))
        style.configure("Custom.Treeview.Heading",
                         background=BG_PANEL,
                         foreground=FG_ACCENT,
                         font=("Candara", 10, "bold"),
                         relief="flat")
        style.map("Custom.Treeview",
                  background=[("selected", FG_ACCENT)],
                  foreground=[("selected", "#1e1e2e")])

        columns = ("Name", "Phone", "Email", "Address")

        tree_frame = tk.Frame(self.right, bg=BG_TABLE)
        tree_frame.pack(fill="both", expand=True)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        vsb.pack(side="right", fill="y")

        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            style="Custom.Treeview",
            yscrollcommand=vsb.set,
        )
        vsb.config(command=self.tree.yview)

        # Column widths
        widths = {"Name": 120, "Phone": 110, "Email": 160, "Address": 160}
        for col in columns:
            self.tree.heading(col, text=col,
                              command=lambda c=col: self._sort_by(c))
            self.tree.column(col, width=widths[col], anchor="w")

        self.tree.pack(fill="both", expand=True)


    # Adding Table Helpers

    def _refresh_table(self):
        """Clear and re-populate the Treeview, applying the search filter."""
        query = self.search_var.get().strip().lower()

        # Removing all rows
        for row in self.tree.get_children():
            self.tree.delete(row)

        # Re-inserting filtered contacts
        shown = 0
        for c in self.contacts:
            if (query in c["name"].lower() or
                query in c["phone"].lower() or
                query in c["email"].lower() or
                query in c["address"].lower()):

                self.tree.insert("", "end",
                                 values=(c["name"], c["phone"],
                                         c["email"], c["address"]))
                shown += 1

        total = len(self.contacts)
        self.count_var.set(f"Showing {shown} of {total} contacts")


    def _sort_by(self, col):
        """Sort the table by clicking a column header."""
        col_map = {"Name": "name", "Phone": "phone",
                   "Email": "email", "Address": "address"}
        key = col_map[col]
        self.contacts.sort(key=lambda c: c[key].lower())
        self._refresh_table()


    def _on_row_select(self, event):
        """When user clicks a row, populate the form fields with that contact."""
        selection = self.tree.selection()
        if not selection:
            return

        values = self.tree.item(selection[0], "values")
        keys   = ["name", "phone", "email", "address"]

        for key, val in zip(keys, values):
            self.form_vars[key].set(val)


    def _get_form_data(self):
        """Read all form fields and return a contact dict."""
        return {key: var.get().strip()
                for key, var in self.form_vars.items()}


    def _find_index(self, name):
        """Return the list index of a contact by name, or -1."""
        for i, c in enumerate(self.contacts):
            if c["name"].lower() == name.lower():
                return i
        return -1


    # Adding CRUD Operations

    def add_contact(self):
        """Validate and add a new contact."""
        data = self._get_form_data()

        # Name and phone are required
        if not data["name"]:
            messagebox.showwarning("Missing Name", "Please enter a contact name.")
            return
        if not data["phone"]:
            messagebox.showwarning("Missing Phone", "Please enter a phone number.")
            return

        # Check for duplicate name
        if self._find_index(data["name"]) != -1:
            messagebox.showwarning("Duplicate",
                f'A contact named "{data["name"]}" already exists.\n'
                 'Use Update to edit it.')
            return

        self.contacts.append(data)
        self._save_contacts()
        self._refresh_table()
        self.clear_form()
        messagebox.showinfo("Added ✅", f'"{data["name"]}" added to contacts.')


    def update_contact(self):
        """Update the selected contact with the current form values."""
        name = self.form_vars["name"].get().strip()
        if not name:
            messagebox.showwarning("No Name", "Select a contact from the table first.")
            return

        idx = self._find_index(name)
        if idx == -1:
            messagebox.showwarning("Not Found",
                f'"{name}" was not found. Use Add to create it.')
            return

        self.contacts[idx] = self._get_form_data()
        self._save_contacts()
        self._refresh_table()
        messagebox.showinfo("Updated ✅", f'"{name}" has been updated.')


    def delete_contact(self):
        """Delete the contact whose name is in the Name field."""
        name = self.form_vars["name"].get().strip()
        if not name:
            messagebox.showwarning("No Selection",
                "Select a contact from the table first.")
            return

        idx = self._find_index(name)
        if idx == -1:
            messagebox.showwarning("Not Found", f'"{name}" was not found.')
            return

        confirm = messagebox.askyesno("Delete Contact",
            f'Delete "{name}" permanently?')
        if confirm:
            self.contacts.pop(idx)
            self._save_contacts()
            self._refresh_table()
            self.clear_form()
            messagebox.showinfo("Deleted 🗑️", f'"{name}" has been deleted.')


    def clear_form(self):
        """Empty all form input fields."""
        for var in self.form_vars.values():
            var.set("")


# Run the App
if __name__ == "__main__":
    root = tk.Tk()
    app  = ContactBook(root)
    root.mainloop()
