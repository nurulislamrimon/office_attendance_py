import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime


class AttendanceView:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = tk.Frame(parent, bg="#f5f5f5")
        self.selected_employee_id = None
        self.create_widgets()

    def create_widgets(self):
        title = tk.Label(self.frame, text="Attendance", font=("Arial", 24, "bold"), bg="#f5f5f5")
        title.pack(pady=20)

        control_frame = tk.Frame(self.frame, bg="#f5f5f5")
        control_frame.pack(pady=10)

        tk.Label(control_frame, text="Date:", bg="#f5f5f5").pack(side=tk.LEFT, padx=5)
        self.date_var = tk.StringVar(value=self.app.current_date.isoformat())
        self.date_entry = tk.Entry(control_frame, textvariable=self.date_var, width=15)
        self.date_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Load", command=self.load_attendance).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Today", command=self.go_today).pack(side=tk.LEFT, padx=5)

        self.emp_frame = tk.Frame(self.frame, bg="#f5f5f5")
        self.emp_frame.pack(pady=10, fill=tk.X, padx=20)

        tk.Label(self.emp_frame, text="Employee:", bg="#f5f5f5").pack(side=tk.LEFT, padx=5)
        self.employee_var = tk.StringVar()
        self.employee_combo = ttk.Combobox(self.emp_frame, textvariable=self.employee_var, width=25)
        self.employee_combo.pack(side=tk.LEFT, padx=5)
        self.employee_combo.bind("<<ComboboxSelected>>", self.on_employee_select)
        self.load_employee_list()

        btn_frame = tk.Frame(self.frame, bg="#f5f5f5")
        btn_frame.pack(pady=10)

        self.buttons = {}
        btns = [
            ("Mark Entry", "entry", "#27ae60"),
            ("Mark Break Out", "tiffin_out", "#f39c12"),
            ("Mark Break In", "tiffin_in", "#e67e22"),
            ("Mark Exit", "exit", "#3498db"),
            ("Mark Leave", "leave", "#e74c3c")
        ]
        for label, key, color in btns:
            btn = tk.Button(btn_frame, text=label, command=lambda k=key: self.mark_action(k),
                           bg=color, fg="white", width=15)
            btn.pack(side=tk.LEFT, padx=5)
            self.buttons[key] = btn

        columns = ("Name", "Entry", "Tiffin Out", "Tiffin In", "Exit", "Working Hrs", "Status")
        self.tree = ttk.Treeview(self.frame, columns=columns, show="headings", height=18)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self.tree.bind("<Double-1>", self.on_double_click)

        self.load_attendance()

    def load_employee_list(self):
        employees = self.app.employee_service.get_all_employees()
        self.employees = {emp.full_name: emp.id for emp in employees}
        self.employee_combo["values"] = list(self.employees.keys())

    def on_employee_select(self, event):
        name = self.employee_var.get()
        self.selected_employee_id = self.employees.get(name)

    def go_today(self):
        self.app.current_date = date.today()
        self.date_var.set(self.app.current_date.isoformat())
        self.load_attendance()

    def load_attendance(self):
        try:
            record_date = date.fromisoformat(self.date_var.get())
        except:
            messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD")
            return

        self.app.current_date = record_date
        self.date_var.set(record_date.isoformat())

        for item in self.tree.get_children():
            self.tree.delete(item)

        employees = self.app.employee_service.get_all_employees()
        for emp in employees:
            attendance = self.app.attendance_service.get_or_create_attendance(emp.id, record_date)
            wh = attendance.calculate_working_hours() or "-"
            status = attendance.get_status()
            entry = attendance.entry_time.strftime("%H:%M") if attendance.entry_time else "-"
            tiffin_out = attendance.tiffin_out_time.strftime("%H:%M") if attendance.tiffin_out_time else "-"
            tiffin_in = attendance.tiffin_in_time.strftime("%H:%M") if attendance.tiffin_in_time else "-"
            exit_t = attendance.exit_time.strftime("%H:%M") if attendance.exit_time else "-"
            tag = self.get_status_tag(attendance)
            self.tree.insert("", tk.END, values=(
                emp.full_name, entry, tiffin_out, tiffin_in, exit_t, wh, status
            ), tags=(tag,))

        self.tree.tag_configure("green", background="#d5f5e3")
        self.tree.tag_configure("yellow", background="#fcf3cf")
        self.tree.tag_configure("red", background="#fadbd8")
        self.tree.tag_configure("gray", background="#f8f9fa")

    def get_status_tag(self, attendance):
        if attendance.casual_leave:
            return "red"
        if attendance.is_complete():
            return "green"
        if attendance.entry_time:
            return "yellow"
        return "gray"

    def mark_action(self, action):
        if not self.selected_employee_id:
            messagebox.showwarning("Warning", "Please select an employee first")
            return

        record_date = self.app.current_date
        current_time = datetime.now().time()

        try:
            if action == "entry":
                self.app.attendance_service.mark_entry(self.selected_employee_id, record_date, current_time)
            elif action == "tiffin_out":
                self.app.attendance_service.mark_tiffin_out(self.selected_employee_id, record_date, current_time)
            elif action == "tiffin_in":
                self.app.attendance_service.mark_tiffin_in(self.selected_employee_id, record_date, current_time)
            elif action == "exit":
                self.app.attendance_service.mark_exit(self.selected_employee_id, record_date, current_time)
            elif action == "leave":
                self.app.attendance_service.mark_leave(self.selected_employee_id, record_date)
            self.load_attendance()
            self.app.dashboard_view.refresh()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def on_double_click(self, event):
        selection = self.tree.selection()
        if not selection:
            return
        item = self.tree.item(selection[0])
        emp_name = item["values"][0]
        emp_id = self.employees.get(emp_name)
        if emp_id:
            self.show_edit_form(emp_id)

    def show_edit_form(self, emp_id):
        attendance = self.app.attendance_service.get_or_create_attendance(emp_id, self.app.current_date)

        top = tk.Toplevel(self.parent)
        top.title("Edit Attendance")
        top.geometry("400x500")

        form_frame = tk.Frame(top, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True)

        emp = self.app.employee_service.get_employee(emp_id)
        tk.Label(form_frame, text=f"Employee: {emp.full_name}", font=("Arial", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=10)

        fields = [
            ("Entry Time (HH:MM)", "entry_time", attendance.entry_time.strftime("%H:%M") if attendance.entry_time else ""),
            ("Tiffin Out (HH:MM)", "tiffin_out_time", attendance.tiffin_out_time.strftime("%H:%M") if attendance.tiffin_out_time else ""),
            ("Tiffin In (HH:MM)", "tiffin_in_time", attendance.tiffin_in_time.strftime("%H:%M") if attendance.tiffin_in_time else ""),
            ("Exit Time (HH:MM)", "exit_time", attendance.exit_time.strftime("%H:%M") if attendance.exit_time else ""),
            ("Note", "note", attendance.note or "")
        ]

        self.form_vars = {}
        for i, (label, key, default) in enumerate(fields):
            tk.Label(form_frame, text=label).grid(row=i+1, column=0, sticky="w", pady=5, padx=10)
            var = tk.StringVar(value=default)
            self.form_vars[key] = var
            tk.Entry(form_frame, textvariable=var, width=20).grid(row=i+1, column=1, pady=5, padx=10)

        leave_var = tk.BooleanVar(value=attendance.casual_leave)
        tk.Checkbutton(form_frame, text="Casual Leave", variable=leave_var).grid(row=len(fields)+1, column=0, columnspan=2, pady=10)

        btn_frame = tk.Frame(top, pady=20)
        btn_frame.pack()

        def save():
            data = {}
            from utils.time_utils import parse_time
            for key, var in self.form_vars.items():
                val = var.get().strip()
                if key.endswith("_time") and val:
                    parsed = parse_time(val)
                    if parsed is None:
                        messagebox.showerror("Error", f"Invalid time format for {key}")
                        return
                    data[key] = parsed
                elif key == "note":
                    data[key] = val if val else None
            data["casual_leave"] = leave_var.get()

            try:
                self.app.attendance_service.update_attendance(attendance.id, **data)
                top.destroy()
                self.load_attendance()
                self.app.dashboard_view.refresh()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(btn_frame, text="Save", command=save, bg="#27ae60", fg="white", width=10).pack(padx=5)

        self.selected_employee_id = None
        self.employee_var.set("")

    def show(self):
        self.frame.pack(fill=tk.BOTH, expand=True)
        self.load_attendance()
        self.load_employee_list()

    def hide(self):
        self.frame.pack_forget()