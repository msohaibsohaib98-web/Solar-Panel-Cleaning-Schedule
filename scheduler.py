import tkinter as tk
from tkinter import ttk, messagebox
from database import fetch_all, execute
from ui_helpers import page_header, make_tree, RecordDialog, selected_id, clear_tree, valid_date

class SchedulerPage(ttk.Frame):
    def __init__(self,parent):
        super().__init__(parent,padding=22)
        page_header(self,"Cleaning Scheduler","Plan appointments, monitor overdue jobs, and update service status.")
        bar=ttk.Frame(self);bar.pack(fill="x")
        ttk.Button(bar,text="＋ New Appointment",style="Primary.TButton",command=self.add).pack(side="left")
        ttk.Button(bar,text="Edit Selected",command=self.edit).pack(side="left",padx=7)
        ttk.Button(bar,text="Mark Completed",command=self.complete).pack(side="left")
        ttk.Button(bar,text="Cancel Appointment",command=self.cancel).pack(side="left",padx=7)
        self.filter=tk.StringVar(value="All")
        ttk.Label(bar,text="Status:").pack(side="left",padx=(20,5))
        cb=ttk.Combobox(bar,textvariable=self.filter,values=["All","Pending","Completed","Cancelled"],state="readonly",width=12)
        cb.pack(side="left");cb.bind("<<ComboboxSelected>>",lambda e:self.refresh())
        self.tree=make_tree(self,("id","customer","panel","cleaning_date","cleaning_time","service_name","frequency","status"))
        self.refresh()

    def refresh(self):
        clear_tree(self.tree)
        sql="""SELECT s.id,c.name,COALESCE('System #'||s.panel_id,'Not specified'),s.cleaning_date,s.cleaning_time,
               s.service_name,s.frequency,s.status FROM cleaning_schedules s JOIN customers c ON c.id=s.customer_id"""
        params=()
        if self.filter.get()!="All":sql+=" WHERE s.status=?";params=(self.filter.get(),)
        sql+=" ORDER BY s.cleaning_date,s.cleaning_time"
        for r in fetch_all(sql,params):self.tree.insert("", "end",iid=r["id"],values=tuple(r))

    def form_fields(self):
        customers=fetch_all("SELECT id,name FROM customers ORDER BY name")
        if not customers:
            messagebox.showwarning("No customers","Please add a customer first.");return None
        systems=fetch_all("""SELECT p.id,c.name FROM solar_panels p JOIN customers c ON c.id=p.customer_id ORDER BY p.id""")
        customer_opts=[f'{r["id"]} - {r["name"]}' for r in customers]
        panel_opts=["None"]+[f'{r["id"]} - {r["name"]}' for r in systems]
        return [("customer","Customer (ID - Name)","choice",customer_opts),("panel","Solar system","choice",panel_opts),
                ("cleaning_date","Cleaning date (YYYY-MM-DD)","text"),("cleaning_time","Time (e.g. 10:30 AM)","text"),
                ("service_name","Service name","text"),("frequency","Frequency","choice",["Weekly","Monthly","Quarterly","One-time"]),
                ("status","Status","choice",["Pending","Completed","Cancelled"]),("notes","Notes","text")]

    def save(self,v,rid=None):
        if not valid_date(v["cleaning_date"],"Cleaning date"):return
        try:
            cid=int(v["customer"].split(" - ",1)[0])
            pid=None if v["panel"]=="None" else int(v["panel"].split(" - ",1)[0])
            data=(cid,pid,v["cleaning_date"],v["cleaning_time"],v["service_name"],v["frequency"],v["status"],v["notes"])
            if rid:execute("""UPDATE cleaning_schedules SET customer_id=?,panel_id=?,cleaning_date=?,cleaning_time=?,service_name=?,frequency=?,status=?,notes=? WHERE id=?""",data+(rid,))
            else:execute("""INSERT INTO cleaning_schedules(customer_id,panel_id,cleaning_date,cleaning_time,service_name,frequency,status,notes) VALUES(?,?,?,?,?,?,?,?)""",data)
            self.refresh()
        except Exception as e:messagebox.showerror("Could not save appointment",str(e))

    def add(self):
        f=self.form_fields()
        if f:
            d=RecordDialog(self,"New Cleaning Appointment",f)
            if d.result:self.save(d.result)

    def edit(self):
        rid=selected_id(self.tree)
        if rid is None:return
        f=self.form_fields()
        if not f:return
        r=fetch_all("SELECT * FROM cleaning_schedules WHERE id=?",(rid,))[0]
        c=next((f'{x["id"]} - {x["name"]}' for x in fetch_all("SELECT id,name FROM customers") if x["id"]==r["customer_id"]),"")
        p="None"
        if r["panel_id"]:
            x=fetch_all("SELECT p.id,c.name FROM solar_panels p JOIN customers c ON c.id=p.customer_id WHERE p.id=?",(r["panel_id"],))
            if x:p=f'{x[0]["id"]} - {x[0]["name"]}'
        init=dict(r);init.update(customer=c,panel=p)
        d=RecordDialog(self,"Edit Appointment",f,init)
        if d.result:self.save(d.result,rid)

    def set_status(self,status):
        rid=selected_id(self.tree)
        if rid is not None:
            execute("UPDATE cleaning_schedules SET status=? WHERE id=?",(status,rid));self.refresh()

    def complete(self):self.set_status("Completed")
    def cancel(self):
        if messagebox.askyesno("Cancel appointment","Cancel selected appointment?"):self.set_status("Cancelled")
