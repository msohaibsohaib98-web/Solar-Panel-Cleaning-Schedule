import tkinter as tk
from tkinter import ttk, messagebox
from database import fetch_all, execute
from ui_helpers import page_header, make_tree, RecordDialog, selected_id, clear_tree

class CustomersPage(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=22)
        page_header(self, "Customer Management", "Create and maintain your solar customer directory.")
        bar = ttk.Frame(self); bar.pack(fill="x")
        ttk.Button(bar, text="＋ Add Customer", style="Primary.TButton", command=self.add).pack(side="left")
        ttk.Button(bar, text="Edit Selected", command=self.edit).pack(side="left", padx=7)
        ttk.Button(bar, text="Delete Selected", command=self.delete).pack(side="left")
        self.search = tk.StringVar()
        ttk.Entry(bar, textvariable=self.search, width=28).pack(side="right", padx=5)
        ttk.Button(bar, text="Search", command=self.refresh).pack(side="right")
        self.tree = make_tree(self, ("id","name","phone","address","email","created_at"))
        self.refresh()

    def refresh(self):
        clear_tree(self.tree)
        term = f"%{self.search.get().strip()}%"
        rows = fetch_all("""SELECT id,name,phone,address,email,created_at FROM customers
                            WHERE name LIKE ? OR phone LIKE ? ORDER BY id DESC""", (term,term))
        for r in rows: self.tree.insert("", "end", iid=r["id"], values=tuple(r))

    def add(self):
        d = RecordDialog(self, "Add Customer", [("name","Customer name","text"),("phone","Phone number","text"),("address","Address","text"),("email","Email","text")])
        if d.result:
            try:
                execute("INSERT INTO customers(name,phone,address,email) VALUES(?,?,?,?)",
                        tuple(d.result[k] for k in ("name","phone","address","email")))
                self.refresh()
            except Exception as e: messagebox.showerror("Database error", str(e))

    def edit(self):
        rid = selected_id(self.tree)
        if rid is None: return
        row = fetch_all("SELECT * FROM customers WHERE id=?", (rid,))[0]
        d = RecordDialog(self, "Edit Customer", [("name","Customer name","text"),("phone","Phone number","text"),("address","Address","text"),("email","Email","text")], dict(row))
        if d.result:
            execute("UPDATE customers SET name=?,phone=?,address=?,email=? WHERE id=?",
                    (d.result["name"],d.result["phone"],d.result["address"],d.result["email"],rid))
            self.refresh()

    def delete(self):
        rid = selected_id(self.tree)
        if rid is None: return
        if messagebox.askyesno("Confirm delete", "Delete this customer and their linked records?"):
            try:
                execute("DELETE FROM customers WHERE id=?", (rid,))
                self.refresh()
            except Exception as e: messagebox.showerror("Delete failed", str(e))
