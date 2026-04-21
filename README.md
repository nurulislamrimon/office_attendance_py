# Attendance Tracking System

A desktop attendance tracking application built with Python, Tkinter, SQLAlchemy, and MySQL.

## Project Structure

```
.
├── app.py                 # Main application entry point
├── config/
│   └── database.py       # Database configuration
├── models/
│   ├── __init__.py
│   ├── employee.py     # Employee model
│   └── attendance.py   # Attendance model
├── services/
│   ├── __init__.py
│   ├── employee_service.py
│   └── attendance_service.py
├── ui/
│   ├── __init__.py
│   ├── dashboard.py
│   ├── employee_view.py
│   └── attendance_view.py
├── utils/
│   └── time_utils.py
├── requirements.txt
├── .env.example
└── README.md
```

## Prerequisites

- Python 3.8+
- MySQL database (running in Docker)
- pip

## Setup

1. **Clone and navigate to the project:**
   ```bash
   cd /path/to/project
   ```

2. **Create virtual environment (optional):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   venv\Scripts\activate     # Windows
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

5. **Create the database:**
   ```sql
   CREATE DATABASE attendance_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

## Running the Application

```bash
python app.py
```

## Database Schema

The tables are created automatically on first run using SQLAlchemy.

### Employees Table
- `id` (INT, AUTO_INCREMENT, PRIMARY KEY)
- `full_name` (VARCHAR(255), NOT NULL)
- `phone_number` (VARCHAR(20))
- `email` (VARCHAR(255))
- `designation` (VARCHAR(255))
- `joining_date` (DATE)
- `is_active` (BOOLEAN, DEFAULT TRUE)

### Attendance Table
- `id` (INT, AUTO_INCREMENT, PRIMARY KEY)
- `employee_id` (INT, FOREIGN KEY → employees.id)
- `date` (DATE)
- `entry_time` (TIME)
- `tiffin_out_time` (TIME)
- `tiffin_in_time` (TIME)
- `exit_time` (TIME)
- `casual_leave` (BOOLEAN, DEFAULT FALSE)
- `note` (VARCHAR(500))

Unique constraint on (employee_id, date).

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| DB_HOST | MySQL host | localhost |
| DB_PORT | MySQL port | 3306 |
| DB_USER | MySQL user | root |
| DB_PASSWORD | MySQL password | root |
| DB_NAME | Database name | attendance_db |

## Features

### Dashboard
- Today's summary showing:
  - Total employees
  - Present count
  - On leave count
  - Late arrivals (after 10:15 AM)
  - Currently inside

### Employee Management
- Create, update, delete employees
- Search by name, email, phone, designation
- View active/inactive status

### Attendance Tracking
- One record per employee per day
- Manual time entry for:
  - Entry time
  - Tiffin out time
  - Tiffin in time
  - Exit time
- Mark as casual leave
- Working hours auto-calculation

### Color Coding
- **Green**: Complete (entry + exit recorded)
- **Yellow**: In progress (entry but no exit)
- **Red**: Leave
- **Gray**: Absent