"""
Input validators utility for SmartTodo.
Includes email verification, password strength checking, and task date constraints.
"""

import re
from datetime import datetime, date
from typing import Tuple

def validate_email(email: str) -> bool:
    """Validate email address format using regular expressions."""
    if not email:
        return False
    email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(email_regex, email.strip()))

def validate_password_strength(password: str) -> Tuple[bool, str]:
    """
    Check password quality. Must be at least 6 characters and 
    contain both letters and numbers.
    """
    if not password:
        return False, "Password cannot be empty."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    if not any(char.isdigit() for char in password):
        return False, "Password must contain at least one digit."
    if not any(char.isalpha() for char in password):
        return False, "Password must contain at least one letter."
    return True, "Password meets criteria."

def validate_due_date(due_date: date) -> Tuple[bool, str]:
    """Ensure the due date is today or a future date."""
    today = date.today()
    if due_date < today:
        return False, "Due date cannot be in the past."
    return True, "Due date is valid."
