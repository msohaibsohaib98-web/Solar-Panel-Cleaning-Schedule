"""Reusable Tkinter helpers and common styling."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

BG = "#F3F6FA"
NAVY = "#17324D"
BLUE = "#2563EB"
GREEN = "#16845B"
RED = "#C0392B"
TEXT = "#1F2937"
MUTED = "#64748B"
WHITE = "#FFFFFF"

def configure_style(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 10))
    style.configure("Title.TLabel", font=("Segoe UI", 21, "bold"), foreground=NAVY)
    style.configure("Subtitle.TLabel", font=("Segoe UI", 10), foreground=MUTED)
    style.configure("TButton", font=("Segoe UI", 10), padding=(11, 7))
    style.configure("Primary.TButton", background=BLUE, foreground=WHITE)
    style.map("Primary.TButton", background=[("active", "#1D4ED8")])
    style.configure("Treeview", font=("Segoe UI", 9), rowheight=29, background=WHITE, fieldbackground=WHITE)
    style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#E5EAF2")
    style.configure("TLabelframe", background=BG)
    style.configure("TLabelframe.Label", background=BG, foreground=NAVY, font=("Segoe UI", 10, "bold"))

def page_header(parent, title, subtitle=""):
    ttk.Label(parent, text=title, style="Title.TLabel").pack(anchor="w", pady=(0, 3))
    if subtitle:
        ttk.Label(parent, text=subtitle, style="Subtitle.TLabel").pack(anchor="w", pady=(0, 15))

def make_tree(parent, columns, headings=None, height=13):
    wrap = ttk.Frame(parent)
    wrap.pack(fill="both", expand=True, pady=(8, 0))
    tree = ttk.Treeview(wrap, columns=columns, show="headings", height=height)
    for col in columns:
        tree.heading(col, text=(headings or {}).get(col, col.replace("_", " ").title()))
        tree.column(col, width=125, minwidth=75, anchor="w")
    y = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
    x = ttk.Scrollbar(wrap, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=y.set, xscrollcommand=x.set)
    tree.grid(row=0, column=0, sticky="nsew")
    y.grid(row=0, column=1, sticky="ns")
    x.grid(row=1, column=0, sticky="ew")
    wrap.rowconfigure(0, weight=1)
    wrap.columnconfigure(0, weight=1)
    return tree

def selected_id(tree):
    selection = tree.selection()
    if not selection:
        messagebox.showwarning("Select record", "Please select a record first.")
        return None
    return int(selection[0])

def valid_date(value, field="Date"):
    try:
        datetime.strptime(value.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        messagebox.showerror("Invalid date", f"{field} must use YYYY-MM-DD format.")
        return False

def clear_tree(tree):
    for item in tree.get_children():
        tree.delete(item)

class RecordDialog(tk.Toplevel):
    """Simple modal form. fields: (key, label, type, options)."""
    def __init__(self, parent, title, fields, initial=None):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=BG)
        self.resizable(True, False)
        self.result = None
        self.vars = {}
        initial = initial or {}
        body = ttk.Frame(self, padding=18)
        body.pack(fill="both", expand=True)
        for row, field in enumerate(fields):
            key, label, kind = field[:3]
            options = field[3] if len(field) > 3 else []
            ttk.Label(body, text=label).grid(row=row, column=0, sticky="w", padx=(0, 12), pady=6)
            var = tk.StringVar(value=str(initial.get(key, "")))
            self.vars[key] = var
            if kind == "choice":
                widget = ttk.Combobox(body, textvariable=var, values=options, state="readonly", width=34)
            else:
                widget = ttk.Entry(body, textvariable=var, width=37)
            widget.grid(row=row, column=1, sticky="ew", pady=6)
        body.columnconfigure(1, weight=1)
        actions = ttk.Frame(body)
        actions.grid(row=len(fields), column=0, columnspan=2, sticky="e", pady=(14, 0))
        ttk.Button(actions, text="Cancel", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(actions, text="Save", style="Primary.TButton", command=self.save).pack(side="right")
        self.transient(parent)
        self.grab_set()
        self.update_idletasks()
        self.geometry(f"+{parent.winfo_rootx()+70}+{parent.winfo_rooty()+50}")
        self.wait_window(self)

    def save(self):
        self.result = {key: var.get().strip() for key, var in self.vars.items()}
        if any(value == "" for value in self.result.values()):
            messagebox.showerror("Required fields", "Please complete all fields.")
            return
        self.destroy()
