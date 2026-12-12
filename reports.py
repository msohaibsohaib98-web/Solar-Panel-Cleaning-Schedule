import csv
import webbrowser
from pathlib import Path
from tkinter import ttk, filedialog, messagebox
from database import fetch_all
from ui_helpers import page_header, make_tree, clear_tree

class ReportsPage(ttk.Frame):
    def __init__(self,parent):
        super().__init__(parent,padding=22)
        page_header(self,"Reports","Review service activity and export customer or maintenance reports.")
        bar=ttk.Frame(self);bar.pack(fill="x")
        ttk.Button(bar,text="Refresh Report",command=self.refresh).pack(side="left")
        ttk.Button(bar,text="Export CSV",style="Primary.TButton",command=self.export_csv).pack(side="left",padx=7)
        ttk.Button(bar,text="Printable HTML",command=self.export_html).pack(side="left")
        self.kind=ttk.StringVar(value="All Services")
        ttk.Combobox(bar,textvariable=self.kind,values=["All Services","Pending Appointments","Completed Appointments"],state="readonly",width=24).pack(side="right")
        self.tree=make_tree(self,("id","customer","date","type","details","status","technician"))
        self.refresh()

    def data(self):
        base="""SELECT s.id,c.name,s.cleaning_date,'Appointment' type,s.service_name details,s.status,'' technician
                 FROM cleaning_schedules s JOIN customers c ON c.id=s.customer_id"""
        if self.kind.get()=="Pending Appointments":
            base+=" WHERE s.status='Pending'"
        elif self.kind.get()=="Completed Appointments":
            base+=" WHERE s.status='Completed'"
        else:
            base="""SELECT l.id,c.name,l.service_date,'Service Log' type,l.service_details,'Completed' status,l.technician
                     FROM service_logs l JOIN customers c ON c.id=l.customer_id"""
        return fetch_all(base+" ORDER BY 3 DESC,1 DESC")

    def refresh(self):
        clear_tree(self.tree)
        for r in self.data():self.tree.insert("", "end",iid=str(r["id"]),values=tuple(r))

    def export_csv(self):
        rows=self.data()
        if not rows:messagebox.showinfo("No data","There are no records to export.");return
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV files","*.csv")],initialfile="solar_cleaning_report.csv")
        if not path:return
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            writer=csv.writer(f);writer.writerow(rows[0].keys())
            for row in rows:writer.writerow(tuple(row))
        messagebox.showinfo("Export complete",f"Report saved to:\n{path}")

    def export_html(self):
        rows=self.data()
        if not rows:messagebox.showinfo("No data","There are no records to print.");return
        path=filedialog.asksaveasfilename(defaultextension=".html",filetypes=[("HTML files","*.html")],initialfile="solar_cleaning_print_report.html")
        if not path:return
        headers=list(rows[0].keys())
        def esc(v):
            return str(v).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        html="""<!doctype html><html><head><meta charset="utf-8"><title>Solar Cleaning Report</title>
        <style>body{font-family:Arial;margin:32px;color:#172b4d}h1{color:#17324d}
        table{border-collapse:collapse;width:100%}th,td{border:1px solid #ccd4df;padding:9px;text-align:left}
        th{background:#e9eff7}@media print{button{display:none}}</style></head><body>
        <h1>Solar Panel Cleaning Report</h1><p>Generated from Solar Panel Cleaning Scheduler.</p>
        <button onclick="window.print()">Print Report</button><table><thead><tr>"""
        html+="".join(f"<th>{esc(h)}</th>" for h in headers)+"</tr></thead><tbody>"
        for r in rows:html+="<tr>"+"".join(f"<td>{esc(v)}</td>" for v in tuple(r))+"</tr>"
        html+="</tbody></table></body></html>"
        Path(path).write_text(html,encoding="utf-8")
        webbrowser.open(Path(path).resolve().as_uri())
        messagebox.showinfo("Report ready","Printable report opened in your browser.")
