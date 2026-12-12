import tkinter as tk
from tkinter import ttk, messagebox
from database import fetch_all, execute
from ui_helpers import page_header, make_tree, RecordDialog, selected_id, clear_tree

class SolarPanelsPage(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=22)
        page_header(self, "Solar Panel Systems", "Register installations and link each system to a customer.")
        bar=ttk.Frame(self); bar.pack(fill="x")
        ttk.Button(bar,text="＋ Register System",style="Primary.TButton",command=self.add).pack(side="left")
        ttk.Button(bar,text="Edit Selected",command=self.edit).pack(side="left",padx=7)
        ttk.Button(bar,text="Delete Selected",command=self.delete).pack(side="left")
        self.tree=make_tree(self,("id","customer","capacity_kw","panel_quantity","location","installation_date"))
        self.refresh()

    def customers(self):
        return fetch_all("SELECT id,name FROM customers ORDER BY name")

    def fields(self):
        customers=self.customers()
        if not customers:
            messagebox.showwarning("No customers","Add a customer before registering a solar system.")
            return None
        opts=[f'{r["id"]} - {r["name"]}' for r in customers]
        return [("customer","Customer (ID - Name)","choice",opts),("capacity_kw","Capacity in KW","text"),
                ("panel_quantity","Panel quantity","text"),("location","Installation location","text"),
                ("installation_date","Installation date (YYYY-MM-DD)","text")]

    def refresh(self):
        clear_tree(self.tree)
        rows=fetch_all("""SELECT p.id,c.name,p.capacity_kw,p.panel_quantity,p.location,p.installation_date
                          FROM solar_panels p JOIN customers c ON c.id=p.customer_id ORDER BY p.id DESC""")
        for r in rows:self.tree.insert("", "end", iid=r["id"], values=tuple(r))

    def save_values(self, values, rid=None):
        try:
            customer_id=int(values["customer"].split(" - ",1)[0])
            capacity=float(values["capacity_kw"]); quantity=int(values["panel_quantity"])
            if capacity<=0 or quantity<=0: raise ValueError("Capacity and panel quantity must be positive.")
            data=(customer_id,capacity,quantity,values["location"],values["installation_date"])
            if rid:
                execute("UPDATE solar_panels SET customer_id=?,capacity_kw=?,panel_quantity=?,location=?,installation_date=? WHERE id=?",data+(rid,))
            else:
                execute("INSERT INTO solar_panels(customer_id,capacity_kw,panel_quantity,location,installation_date) VALUES(?,?,?,?,?)",data)
            self.refresh()
        except ValueError as e:messagebox.showerror("Invalid input",str(e))
        except Exception as e:messagebox.showerror("Database error",str(e))

    def add(self):
        f=self.fields()
        if f:
            d=RecordDialog(self,"Register Solar System",f)
            if d.result:self.save_values(d.result)

    def edit(self):
        rid=selected_id(self.tree)
        if rid is None:return
        f=self.fields()
        if not f:return
        row=fetch_all("SELECT * FROM solar_panels WHERE id=?",(rid,))[0]
        customer=next((f'{r["id"]} - {r["name"]}' for r in self.customers() if r["id"]==row["customer_id"]),"")
        initial=dict(row);initial["customer"]=customer
        d=RecordDialog(self,"Edit Solar System",f,initial)
        if d.result:self.save_values(d.result,rid)

    def delete(self):
        rid=selected_id(self.tree)
        if rid and messagebox.askyesno("Confirm","Delete selected solar system?"):
            execute("DELETE FROM solar_panels WHERE id=?",(rid,));self.refresh()
