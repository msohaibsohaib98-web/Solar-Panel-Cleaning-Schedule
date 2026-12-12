import tkinter as tk
from tkinter import ttk, messagebox
from database import fetch_all, execute
from ui_helpers import page_header, make_tree, RecordDialog, selected_id, clear_tree, valid_date

class ServiceLogPage(ttk.Frame):
    def __init__(self,parent):
        super().__init__(parent,padding=22)
        page_header(self,"Service Log","Record completed cleaning work and keep a searchable maintenance history.")
        bar=ttk.Frame(self);bar.pack(fill="x")
        ttk.Button(bar,text="＋ Record Service",style="Primary.TButton",command=self.add).pack(side="left")
        ttk.Button(bar,text="Edit Selected",command=self.edit).pack(side="left",padx=7)
        ttk.Button(bar,text="Delete Selected",command=self.delete).pack(side="left")
        self.search=tk.StringVar()
        ttk.Entry(bar,textvariable=self.search,width=25).pack(side="right",padx=5)
        ttk.Button(bar,text="Search",command=self.refresh).pack(side="right")
        self.tree=make_tree(self,("id","customer","service_date","service_details","technician","notes"))
        self.refresh()

    def fields(self):
        cs=fetch_all("SELECT id,name FROM customers ORDER BY name")
        if not cs:messagebox.showwarning("No customers","Add a customer first.");return None
        ps=fetch_all("SELECT id,customer_id FROM solar_panels ORDER BY id")
        ss=fetch_all("SELECT id,customer_id FROM cleaning_schedules ORDER BY id DESC")
        return [("customer","Customer (ID - Name)","choice",[f'{r["id"]} - {r["name"]}' for r in cs]),
                ("panel","Solar system","choice",["None"]+[f'{r["id"]} - System {r["id"]}' for r in ps]),
                ("schedule","Related appointment","choice",["None"]+[f'{r["id"]} - Appointment' for r in ss]),
                ("service_date","Service date (YYYY-MM-DD)","text"),("service_details","Service details","text"),
                ("technician","Technician name","text"),("notes","Service notes","text")]

    def refresh(self):
        clear_tree(self.tree);term=f'%{self.search.get().strip()}%'
        rows=fetch_all("""SELECT l.id,c.name,l.service_date,l.service_details,l.technician,l.notes
                          FROM service_logs l JOIN customers c ON c.id=l.customer_id
                          WHERE c.name LIKE ? OR l.technician LIKE ? OR l.service_details LIKE ? OR l.notes LIKE ?
                          ORDER BY l.service_date DESC,l.id DESC""",(term,term,term,term))
        for r in rows:self.tree.insert("", "end",iid=r["id"],values=tuple(r))

    def save(self,v,rid=None):
        if not valid_date(v["service_date"],"Service date"):return
        try:
            cid=int(v["customer"].split(" - ",1)[0])
            pid=None if v["panel"]=="None" else int(v["panel"].split(" - ",1)[0])
            sid=None if v["schedule"]=="None" else int(v["schedule"].split(" - ",1)[0])
            data=(cid,pid,sid,v["service_date"],v["service_details"],v["technician"],v["notes"])
            if rid:
                execute("""UPDATE service_logs SET customer_id=?,panel_id=?,schedule_id=?,service_date=?,service_details=?,technician=?,notes=? WHERE id=?""",data+(rid,))
            else:
                execute("""INSERT INTO service_logs(customer_id,panel_id,schedule_id,service_date,service_details,technician,notes) VALUES(?,?,?,?,?,?,?)""",data)
            if sid:execute("UPDATE cleaning_schedules SET status='Completed' WHERE id=?",(sid,))
            self.refresh()
        except Exception as e:messagebox.showerror("Could not save service",str(e))

    def add(self):
        f=self.fields()
        if f:
            d=RecordDialog(self,"Record Completed Service",f)
            if d.result:self.save(d.result)

    def edit(self):
        rid=selected_id(self.tree)
        if rid is None:return
        f=self.fields()
        if not f:return
        r=fetch_all("SELECT * FROM service_logs WHERE id=?",(rid,))[0]
        c=next((f'{x["id"]} - {x["name"]}' for x in fetch_all("SELECT id,name FROM customers") if x["id"]==r["customer_id"]),"")
        p="None" if not r["panel_id"] else f'{r["panel_id"]} - System {r["panel_id"]}'
        s="None" if not r["schedule_id"] else f'{r["schedule_id"]} - Appointment'
        init=dict(r);init.update(customer=c,panel=p,schedule=s)
        d=RecordDialog(self,"Edit Service Record",f,init)
        if d.result:self.save(d.result,rid)

    def delete(self):
        rid=selected_id(self.tree)
        if rid and messagebox.askyesno("Confirm","Delete selected service record?"):
            execute("DELETE FROM service_logs WHERE id=?",(rid,));self.refresh()
