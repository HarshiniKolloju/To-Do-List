"""
Helper utility functions for dates, greetings, and statistical calculations.
"""

from datetime import datetime, date, timedelta
import logging
from typing import Dict, Any, List

logger = logging.getLogger("SmartTodo.Helpers")

def get_greeting() -> str:
    """Return a greeting based on the current system time."""
    current_hour = datetime.now().hour
    if current_hour < 12:
        return "Good morning"
    elif current_hour < 17:
        return "Good afternoon"
    else:
        return "Good evening"

def get_formatted_now() -> Dict[str, str]:
    """Return current date and time formatted in standard display formats."""
    now = datetime.now()
    return {
        "date": now.strftime("%A, %B %d, %Y"),
        "time": now.strftime("%I:%M %p"),
        "datetime": now.strftime("%Y-%m-%d %H:%M:%S")
    }

def get_relative_time_string(date_str: str) -> str:
    """
    Generate a relative time description (e.g., 'Due in 2 days', 'Overdue by 1 day', 'Due today').
    Input expects YYYY-MM-DD.
    """
    try:
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        today = date.today()
        diff = target_date - today
        
        if diff.days == 0:
            return "Due today"
        elif diff.days == 1:
            return "Due tomorrow"
        elif diff.days > 1:
            return f"Due in {diff.days} days"
        elif diff.days == -1:
            return "Overdue by 1 day"
        else:
            return f"Overdue by {abs(diff.days)} days"
    except Exception as e:
        logger.error("Error formatting relative time: %s", str(e))
        return date_str

def calculate_completion_stats(tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate and return completion and status count metrics."""
    total = len(tasks)
    if total == 0:
        return {
            "total": 0,
            "completed": 0,
            "pending": 0,
            "overdue": 0,
            "pct_complete": 0.0,
            "pct_pending": 0.0
        }
        
    completed = sum(1 for t in tasks if t.get("status") == "Completed")
    pending = total - completed
    
    # Calculate overdue tasks (Pending status and due date is prior to today)
    today_str = date.today().strftime("%Y-%m-%d")
    overdue = sum(
        1 for t in tasks 
        if t.get("status") == "Pending" and t.get("due_date", "") < today_str
    )
    
    pct_complete = round((completed / total) * 100, 1)
    pct_pending = round((pending / total) * 100, 1)
    
    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "overdue": overdue,
        "pct_complete": pct_complete,
        "pct_pending": pct_pending
    }
