from datetime import time, datetime


def parse_time(time_str):
    if not time_str:
        return None
    if isinstance(time_str, time):
        return time_str
    try:
        if ":" in time_str:
            parts = time_str.split(":")
            hour = int(parts[0])
            minute = int(parts[1]) if len(parts) > 1 else 0
            return time(hour, minute)
        return None
    except (ValueError, IndexError):
        return None


def format_time(t):
    if not t:
        return ""
    if isinstance(t, str):
        return t
    return t.strftime("%H:%M")


def validate_time_input(value):
    if not value:
        return True
    t = parse_time(value)
    return t is not None


def get_current_time():
    now = datetime.now()
    return time(now.hour, now.minute)