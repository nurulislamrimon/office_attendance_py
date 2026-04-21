from datetime import date
from models import Employee
from config.database import get_session


class EmployeeService:
    def __init__(self):
        self.session = get_session()

    def create_employee(self, full_name, phone_number=None, email=None,
                       designation=None, joining_date=None):
        try:
            if isinstance(joining_date, str):
                joining_date = date.fromisoformat(joining_date)
            employee = Employee(
                full_name=full_name,
                phone_number=phone_number,
                email=email,
                designation=designation,
                joining_date=joining_date,
                is_active=True
            )
            self.session.add(employee)
            self.session.commit()
            self.session.refresh(employee)
            return employee
        except Exception as e:
            self.session.rollback()
            raise e

    def get_employee(self, emp_id):
        return self.session.query(Employee).filter(Employee.id == emp_id).first()

    def get_all_employees(self, active_only=True):
        query = self.session.query(Employee)
        if active_only:
            query = query.filter(Employee.is_active == True)
        return query.order_by(Employee.full_name).all()

    def search_employees(self, search_term):
        search = f"%{search_term}%"
        return self.session.query(Employee).filter(
            (Employee.full_name.like(search)) |
            (Employee.email.like(search)) |
            (Employee.phone_number.like(search)) |
            (Employee.designation.like(search))
        ).all()

    def update_employee(self, emp_id, **kwargs):
        try:
            employee = self.get_employee(emp_id)
            if not employee:
                return None
            for key, value in kwargs.items():
                if hasattr(employee, key):
                    if key == "joining_date" and isinstance(value, str):
                        value = date.fromisoformat(value)
                    setattr(employee, key, value)
            self.session.commit()
            self.session.refresh(employee)
            return employee
        except Exception as e:
            self.session.rollback()
            raise e

    def delete_employee(self, emp_id):
        try:
            employee = self.get_employee(emp_id)
            if not employee:
                return False
            employee.is_active = False
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            raise e

    def close(self):
        self.session.close()