import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date


class EmployeeView:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = tk.Frame(parent, bg="#f5f5f5")
        self.current_employee = None
        self.create_widgets()

    def create_widgets(self):
        title = tk.Label(self.frame, text="Employees", font=("Arial", 24, "bold"), bg="#f5f5f5")
        title.pack(pady=20)

        search_frame = tk.Frame(self.frame, bg="#f5f5f5")
        search_frame.pack(pady=10)

        tk.Label(search_frame, text="Search:", bg="#f5f5f5").pack(side=tk.LEFT, padx=5)
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="Search", command=self.search_employees).pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="Show All", command=self.load_employees).pack(side=tk.LEFT, padx=5)

        btn_frame = tk.Frame(self.frame, bg="#f5f5f5")
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Add Employee", command=self.show_add_form, bg="#27ae60", fg="white").pack(side=tk.LEFT, padx=5)

        columns = ("ID", "Name", "Phone", "Email", "Designation", "Joining Date", "Active")
        self.tree = ttk.Treeview(self.frame, columns=columns, show="headings", height=20)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self.tree.bind("<Double-1>", self.on_double_click)

        self.load_employees()

    def load_employees(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        employees = self.app.employee_service.get_all_employees()
        for emp in employees:
            self.tree.insert("", tk.END, values=(
                emp.id,
                emp.full_name,
                emp.phone_number or "",
                emp.email or "",
                emp.designation or "",
                emp.joining_date.isoformat() if emp.joining_date else "",
                "Yes" if emp.is_active else "No"
            ))

    def search_employees(self):
        term = self.search_var.get().strip()
        if not term:
            self.load_employees()
            return
        for item in self.tree.get_children():
            self.tree.delete(item)
        employees = self.app.employee_service.search_employees(term)
        for emp in employees:
            self.tree.insert("", tk.END, values=(
                emp.id,
                emp.full_name,
                emp.phone_number or "",
                emp.email or "",
                emp.designation or "",
                emp.joining_date.isoformat() if emp.joining_date else "",
                "Yes" if emp.is_active else "No"
            ))

    def on_double_click(self, event):
        selection = self.tree.selection()
        if not selection:
            return
        item = self.tree.item(selection[0])
        emp_id = item["values"][0]
        self.show_edit_form(emp_id)

    def show_add_form(self):
        self.show_form(None)

    def show_edit_form(self, emp_id=None):
        self.show_form(emp_id)

    def show_form(self, emp_id=None):
        is_edit = emp_id is not None
        employee = None
        if is_edit:
            employee = self.app.employee_service.get_employee(emp_id)

        top = tk.Toplevel(self.parent)
        top.title("Edit Employee" if is_edit else "Add Employee")
        top.geometry("400x450")

        form_frame = tk.Frame(top, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True)

        fields = [
            ("Full Name", "full_name"),
            ("Phone Number", "phone_number"),
            ("Email", "email"),
            ("Designation", "designation"),
            ("Joining Date (YYYY-MM-DD)", "joining_date")
        ]

        self.form_vars = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(form_frame, text=label).grid(row=i, column=0, sticky="w", pady=5, padx=10)
            var = tk.StringVar()
            if employee and hasattr(employee, key):
                val = getattr(employee, key)
                if isinstance(val, date):
                    val = val.isoformat()
                elif val is None:
                    val = ""
                var.set(str(val))
            self.form_vars[key] = var
            tk.Entry(form_frame, textvariable=var, width=30).grid(row=i, column=1, pady=5, padx=10)

        tk.Label(form_frame, text="Active").grid(row=len(fields), column=0, sticky="w", pady=5, padx=10)
        active_var = tk.BooleanVar(value=employee.is_active if employee else True)
        tk.Checkbutton(form_frame, variable=active_var).grid(row=len(fields), column=1, sticky="w", pady=5, padx=10)

        btn_frame = tk.Frame(top, pady=20)
        btn_frame.pack()

        def save():
            data = {}
            for key, var in self.form_vars.items():
                val = var.get().strip()
                if key == "joining_date" and val:
                    try:
                        val = date.fromisoformat(val)
                    except:
                        messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD")
                        return
                data[key] = val if val else None
            data["is_active"] = active_var.get()

            try:
                if is_edit:
                    self.app.employee_service.update_employee(emp_id, **data)
                else:
                    self.app.employee_service.create_employee(**data)
                top.destroy()
                self.load_employees()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(btn_frame, text="Save", command=save, bg="#27ae60", fg="white", width=10).pack(side=tk.LEFT, padx=5)
        if is_edit:
            tk.Button(btn_frame, text="Delete", command=lambda: self.delete_employee(emp_id, top),
                     bg="#e74c3c", fg="white", width=10).pack(side=tk.LEFT, padx=5)

    def delete_employee(self, emp_id, top):
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this employee?"):
            try:
                self.app.employee_service.delete_employee(emp_id)
                top.destroy()
                self.load_employees()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def show(self):
        self.frame.pack(fill=tk.BOTH, expand=True)
        self.load_employees()

    def hide(self):
        self.frame.pack_forget()