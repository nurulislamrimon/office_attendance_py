from sqlalchemy import Column, Integer, String, Date, Time, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from config.database import Base


class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (
        UniqueConstraint("employee_id", "date", name="unique_employee_date"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    date = Column(Date, nullable=False)

    entry_time = Column(Time, nullable=True)
    tiffin_out_time = Column(Time, nullable=True)
    tiffin_in_time = Column(Time, nullable=True)
    exit_time = Column(Time, nullable=True)

    casual_leave = Column(Boolean, default=False)
    note = Column(String(500), nullable=True)

    employee = relationship("Employee", backref="attendances")

    def to_dict(self):
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "date": self.date.isoformat() if self.date else None,
            "entry_time": self.entry_time.strftime("%H:%M") if self.entry_time else None,
            "tiffin_out_time": self.tiffin_out_time.strftime("%H:%M") if self.tiffin_out_time else None,
            "tiffin_in_time": self.tiffin_in_time.strftime("%H:%M") if self.tiffin_in_time else None,
            "exit_time": self.exit_time.strftime("%H:%M") if self.exit_time else None,
            "casual_leave": self.casual_leave,
            "note": self.note,
            "working_hours": self.calculate_working_hours(),
            "status": self.get_status()
        }

    def calculate_working_hours(self):
        if not self.entry_time or not self.exit_time:
            return None
        break_duration = 0
        if self.tiffin_out_time and self.tiffin_in_time:
            tiffin_start = self.tiffin_out_time.hour * 60 + self.tiffin_out_time.minute
            tiffin_end = self.tiffin_in_time.hour * 60 + self.tiffin_in_time.minute
            break_duration = tiffin_end - tiffin_start
        entry_minutes = self.entry_time.hour * 60 + self.entry_time.minute
        exit_minutes = self.exit_time.hour * 60 + self.exit_time.minute
        total_minutes = exit_minutes - entry_minutes - break_duration
        if total_minutes < 0:
            total_minutes = 0
        hours = total_minutes // 60
        mins = total_minutes % 60
        return f"{hours}h {mins}m"

    def get_status(self):
        if self.casual_leave:
            return "Leave"
        if self.entry_time:
            return "Present"
        return "Absent"

    def is_complete(self):
        return self.entry_time and self.exit_time and not self.casual_leave

    def is_late(self):
        from config.database import config
        if not self.entry_time:
            return False
        late_hour = config.LATE_THRESHOLD_HOUR
        late_minute = config.LATE_THRESHOLD_MINUTE
        entry_minutes = self.entry_time.hour * 60 + self.entry_time.minute
        late_minutes = late_hour * 60 + late_minute
        return entry_minutes > late_minutes