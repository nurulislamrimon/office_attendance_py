from datetime import date, datetime, time
from models import Attendance, Employee
from config.database import get_session
from sqlalchemy.exc import IntegrityError


class AttendanceService:
    def __init__(self):
        self.session = get_session()

    def get_or_create_attendance(self, employee_id, record_date):
        if isinstance(record_date, str):
            record_date = date.fromisoformat(record_date)
        attendance = self.session.query(Attendance).filter(
            Attendance.employee_id == employee_id,
            Attendance.date == record_date
        ).first()
        if not attendance:
            attendance = Attendance(
                employee_id=employee_id,
                date=record_date,
                casual_leave=False
            )
            self.session.add(attendance)
            try:
                self.session.commit()
                self.session.refresh(attendance)
            except IntegrityError:
                self.session.rollback()
                attendance = self.session.query(Attendance).filter(
                    Attendance.employee_id == employee_id,
                    Attendance.date == record_date
                ).first()
        return attendance

    def get_attendance_by_date(self, record_date):
        if isinstance(record_date, str):
            record_date = date.fromisoformat(record_date)
        return self.session.query(Attendance).filter(
            Attendance.date == record_date
        ).all()

    def get_attendance_by_employee(self, employee_id, start_date=None, end_date=None):
        query = self.session.query(Attendance).filter(
            Attendance.employee_id == employee_id
        )
        if start_date:
            if isinstance(start_date, str):
                start_date = date.fromisoformat(start_date)
            query = query.filter(Attendance.date >= start_date)
        if end_date:
            if isinstance(end_date, str):
                end_date = date.fromisoformat(end_date)
            query = query.filter(Attendance.date <= end_date)
        return query.order_by(Attendance.date.desc()).all()

    def get_dashboard_summary(self, record_date):
        if isinstance(record_date, str):
            record_date = date.fromisoformat(record_date)
        employees = self.session.query(Employee).filter(Employee.is_active == True).all()
        attendances = self.get_attendance_by_date(record_date)
        attendance_dict = {a.employee_id: a for a in attendances}
        total = len(employees)
        present = sum(1 for a in attendances if a.entry_time and not a.casual_leave)
        on_leave = sum(1 for a in attendances if a.casual_leave)
        late = sum(1 for a in attendances if a.is_late())
        inside = sum(1 for a in attendances if a.entry_time and not a.exit_time and not a.casual_leave)
        return {
            "total": total,
            "present": present,
            "on_leave": on_leave,
            "late": late,
            "inside": inside,
            "absent": total - present - on_leave
        }

    def mark_entry(self, employee_id, record_date, entry_time):
        attendance = self.get_or_create_attendance(employee_id, record_date)
        attendance.entry_time = entry_time
        self.session.commit()
        return attendance

    def mark_tiffin_out(self, employee_id, record_date, tiffin_out_time):
        attendance = self.get_or_create_attendance(employee_id, record_date)
        attendance.tiffin_out_time = tiffin_out_time
        self.session.commit()
        return attendance

    def mark_tiffin_in(self, employee_id, record_date, tiffin_in_time):
        attendance = self.get_or_create_attendance(employee_id, record_date)
        attendance.tiffin_in_time = tiffin_in_time
        self.session.commit()
        return attendance

    def mark_exit(self, employee_id, record_date, exit_time):
        attendance = self.get_or_create_attendance(employee_id, record_date)
        attendance.exit_time = exit_time
        self.session.commit()
        return attendance

    def mark_leave(self, employee_id, record_date, is_leave=True):
        attendance = self.get_or_create_attendance(employee_id, record_date)
        attendance.casual_leave = is_leave
        if is_leave:
            attendance.entry_time = None
            attendance.tiffin_out_time = None
            attendance.tiffin_in_time = None
            attendance.exit_time = None
        self.session.commit()
        return attendance

    def update_attendance(self, attendance_id, **kwargs):
        try:
            attendance = self.session.query(Attendance).filter(
                Attendance.id == attendance_id
            ).first()
            if not attendance:
                return None
            for key, value in kwargs.items():
                if hasattr(attendance, key) and key not in ("id", "employee_id", "date", "employee"):
                    setattr(attendance, key, value)
            self.session.commit()
            self.session.refresh(attendance)
            return attendance
        except Exception as e:
            self.session.rollback()
            raise e

    def get_monthly_summary(self, employee_id, year, month):
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)
        attendances = self.get_attendance_by_employee(employee_id, start_date, end_date)
        total_days = len(attendances)
        present_days = sum(1 for a in attendances if a.entry_time and not a.casual_leave)
        leave_days = sum(1 for a in attendances if a.casual_leave)
        working_hours_list = []
        for a in attendances:
            wh = a.calculate_working_hours()
            if wh:
                parts = wh.replace("h", "").replace("m", "").split()
                if len(parts) == 2:
                    working_hours_list.append(int(parts[0]) * 60 + int(parts[1]))
        avg_minutes = sum(working_hours_list) / len(working_hours_list) if working_hours_list else 0
        avg_hours = avg_minutes // 60
        avg_mins = int(avg_minutes % 60)
        return {
            "total_days": total_days,
            "present_days": present_days,
            "leave_days": leave_days,
            "avg_working_hours": f"{avg_hours}h {avg_mins}m"
        }

    def close(self):
        self.session.close()