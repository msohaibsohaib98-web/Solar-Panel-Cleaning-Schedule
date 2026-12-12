from tkinter import ttk
from datetime import date
from database import fetch_all
from ui_helpers import page_header, make_tree, clear_tree, BG, WHITE, NAVY, BLUE, GREEN

class DashboardPage(ttk.Frame):
    def __init__(self,parent):
        super().__init__(parent,padding=22)
        page_header(self,"Dashboard","Overview of customers, solar installations, and cleaning activity.")
        self.cards=ttk.Frame(self);self.cards.pack(fill="x",pady=(4,18))
        self.card_values=[]
        for title in ["Customers","Solar Systems","Upcoming Jobs","Completed Services","Pending Services"]:
            box=ttk.Frame(self.cards,padding=15,relief="solid",borderwidth=1)
            box.pack(side="left",fill="both",expand=True,padx=(0,9))
            ttk.Label(box,text=title,foreground="#64748B").pack(anchor="w")
            value=ttk.Label(box,text="0",font=("Segoe UI",22,"bold"),foreground=NAVY)
            value.pack(anchor="w",pady=(5,0));self.card_values.append(value)
        ttk.Label(self,text="Recent Service Activities",font=("Segoe UI",13,"bold"),foreground=NAVY).pack(anchor="w")
        self.tree=make_tree(self,("date","customer","details","technician"),height=10)
        self.refresh()

    def refresh(self):
        values=[
            fetch_all("SELECT COUNT(*) n FROM customers")[0]["n"],
            fetch_all("SELECT COUNT(*) n FROM solar_panels")[0]["n"],
            fetch_all("SELECT COUNT(*) n FROM cleaning_schedules WHERE status='Pending' AND cleaning_date>=?",(date.today().isoformat(),))[0]["n"],
            fetch_all("SELECT COUNT(*) n FROM service_logs")[0]["n"],
            fetch_all("SELECT COUNT(*) n FROM cleaning_schedules WHERE status='Pending'")[0]["n"],
        ]
        for label,value in zip(self.card_values,values):label.config(text=str(value))
        clear_tree(self.tree)
        rows=fetch_all("""SELECT l.service_date,c.name,l.service_details,l.technician
                          FROM service_logs l JOIN customers c ON c.id=l.customer_id
                          ORDER BY l.service_date DESC,l.id DESC LIMIT 12""")
        for r in rows:self.tree.insert("", "end",values=tuple(r))
