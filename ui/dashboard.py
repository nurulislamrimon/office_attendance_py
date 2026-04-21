import tkinter as tk
from tkinter import ttk


class DashboardView:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = tk.Frame(parent, bg="#f5f5f5")
        self.create_widgets()

    def create_widgets(self):
        title = tk.Label(self.frame, text="Dashboard", font=("Arial", 24, "bold"), bg="#f5f5f5")
        title.pack(pady=20)

        stats_frame = tk.Frame(self.frame, bg="#f5f5f5")
        stats_frame.pack(pady=20)

        self.stats_labels = {}
        stats = [
            ("Total Employees", "total", "#3498db"),
            ("Present", "present", "#27ae60"),
            ("On Leave", "on_leave", "#f39c12"),
            ("Late", "late", "#e74c3c"),
            ("Inside", "inside", "#9b59b6")
        ]
        for i, (label, key, color) in enumerate(stats):
            card = tk.Frame(stats_frame, bg=color, width=150, height=100)
            card.grid(row=0, column=i, padx=10, pady=10)
            card.grid_propagate(False)
            lbl = tk.Label(card, text="0", font=("Arial", 32, "bold"), bg=color, fg="white")
            lbl.pack(pady=20)
            lbl_name = tk.Label(card, text=label, font=("Arial", 12), bg=color, fg="white")
            lbl_name.pack()
            self.stats_labels[key] = lbl

        self.refresh()

    def refresh(self):
        summary = self.app.attendance_service.get_dashboard_summary(self.app.current_date)
        self.stats_labels["total"].config(text=str(summary["total"]))
        self.stats_labels["present"].config(text=str(summary["present"]))
        self.stats_labels["on_leave"].config(text=str(summary["on_leave"]))
        self.stats_labels["late"].config(text=str(summary["late"]))
        self.stats_labels["inside"].config(text=str(summary["inside"]))

    def show(self):
        self.frame.pack(fill=tk.BOTH, expand=True)
        self.refresh()

    def hide(self):
        self.frame.pack_forget()