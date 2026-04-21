import tkinter as tk
from tkinter import messagebox
from datetime import date
from config.database import init_db
from services import EmployeeService, AttendanceService
from ui import DashboardView, EmployeeView, AttendanceView


class AttendanceApp:
    def __init__(self):
        try:
            init_db()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to connect to database: {e}")
            raise

        self.root = tk.Tk()
        self.root.title("Attendance Tracking System")
        self.root.geometry("1100x700")

        self.employee_service = EmployeeService()
        self.attendance_service = AttendanceService()
        self.current_date = date.today()

        self.create_sidebar()
        self.create_content_area()
        self.show_dashboard()

    def create_sidebar(self):
        sidebar = tk.Frame(self.root, bg="#2c3e50", width=200)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)

        title = tk.Label(sidebar, text="Attendance", font=("Arial", 18, "bold"), bg="#2c3e50", fg="white")
        title.pack(pady=20)

        nav_buttons = [
            ("Dashboard", self.show_dashboard),
            ("Employees", self.show_employees),
            ("Attendance", self.show_attendance)
        ]

        for text, command in nav_buttons:
            btn = tk.Button(sidebar, text=text, command=command,
                           bg="#34495e", fg="white", font=("Arial", 12),
                           relief=tk.FLAT, width=15, height=2)
            btn.pack(pady=5, padx=10)

        tk.Button(sidebar, text="Exit", command=self.root.quit,
                 bg="#e74c3c", fg="white", font=("Arial", 12),
                 relief=tk.FLAT, width=15, height=2).pack(side=tk.BOTTOM, pady=20)

    def create_content_area(self):
        self.content = tk.Frame(self.root, bg="#f5f5f5")
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.dashboard_view = DashboardView(self.content, self)
        self.employee_view = EmployeeView(self.content, self)
        self.attendance_view = AttendanceView(self.content, self)

    def show_dashboard(self):
        self.hide_all_views()
        self.dashboard_view.show()

    def show_employees(self):
        self.hide_all_views()
        self.employee_view.show()

    def show_attendance(self):
        self.hide_all_views()
        self.attendance_view.show()

    def hide_all_views(self):
        self.dashboard_view.hide()
        self.employee_view.hide()
        self.attendance_view.hide()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = AttendanceApp()
    app.run()