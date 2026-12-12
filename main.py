"""Application entry point."""
import tkinter as tk
from tkinter import ttk, messagebox
from database import initialize_database
from ui_helpers import configure_style, BG, NAVY, WHITE
from dashboard import DashboardPage
from customers import CustomersPage
from solar_panels import SolarPanelsPage
from scheduler import SchedulerPage
from service_log import ServiceLogPage
from reports import ReportsPage

class SolarCleaningApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Solar Panel Cleaning Scheduler and Service Log")
        self.geometry("1280x780")
        self.minsize(1020,650)
        self.configure(bg=BG)
        configure_style(self)
        self.pages={}
        self._build_layout()
        self.show_page("Dashboard")

    def _build_layout(self):
        header=tk.Frame(self,bg=NAVY,height=66)
        header.pack(side="top",fill="x")
        header.pack_propagate(False)
        tk.Label(header,text="☀  SOLAR CARE",bg=NAVY,fg=WHITE,font=("Segoe UI",17,"bold")).pack(side="left",padx=24)
        tk.Label(header,text="Cleaning Scheduler & Service Log",bg=NAVY,fg="#DCE7F5",font=("Segoe UI",10)).pack(side="left",padx=8)
        body=tk.Frame(self,bg=BG);body.pack(fill="both",expand=True)
        sidebar=tk.Frame(body,bg="#10283F",width=220);sidebar.pack(side="left",fill="y");sidebar.pack_propagate(False)
        tk.Label(sidebar,text="WORKSPACE",bg="#10283F",fg="#9FB3C8",font=("Segoe UI",9,"bold")).pack(anchor="w",padx=20,pady=(24,12))
        self.content=tk.Frame(body,bg=BG);self.content.pack(side="left",fill="both",expand=True)
        items=[
            ("Dashboard",DashboardPage),("Customers",CustomersPage),("Solar Panels",SolarPanelsPage),
            ("Cleaning Scheduler",SchedulerPage),("Service Log",ServiceLogPage),("Reports",ReportsPage)
        ]
        for name,cls in items:
            self.pages[name]=cls(self.content)
            btn=tk.Button(sidebar,text="  "+name,anchor="w",relief="flat",bd=0,
                          bg="#10283F",fg=WHITE,activebackground="#254766",activeforeground=WHITE,
                          font=("Segoe UI",10),padx=18,pady=12,command=lambda n=name:self.show_page(n))
            btn.pack(fill="x",padx=8,pady=2)
        tk.Label(sidebar,text="Local SQLite Database\nData stays on this computer",bg="#10283F",fg="#9FB3C8",
                 font=("Segoe UI",8),justify="left").pack(side="bottom",anchor="w",padx=18,pady=18)

    def show_page(self,name):
        for page in self.pages.values():page.pack_forget()
        page=self.pages[name]
        page.pack(fill="both",expand=True)
        if hasattr(page,"refresh"):page.refresh()

def main():
    try:
        initialize_database()
        app=SolarCleaningApp()
        app.mainloop()
    except Exception as exc:
        messagebox.showerror("Application error",f"The application could not start:\n{exc}")
        raise

if __name__=="__main__":
    main()
