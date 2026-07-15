"""
History logging and management module for SmartTodo.
Manages user activity logs.
"""

import logging
from typing import List, Dict, Any, Optional
from modules.json_database import save_history, get_history, clear_history

logger = logging.getLogger("SmartTodo.HistoryManager")

def log_activity(username: str, task_id: Optional[str], action: str, description: str) -> bool:
    """
    Log an event to the activity history.
    Actions can be: 'Registration', 'Login', 'Logout', 'Task Created', 
    'Task Updated', 'Task Deleted', 'Task Completed', 'Task Reopened'.
    """
    try:
        success = save_history(username, task_id, action, description)
        if not success:
            logger.error("Failed to log activity '%s' for user '%s'", action, username)
        return success
    except Exception as e:
        logger.error("Exception occurred while logging activity: %s", str(e))
        return False

def get_user_history(username: str) -> List[Dict[str, Any]]:
    """Retrieve all history entries for a specific user."""
    return get_history(username)

def clear_user_history(username: str) -> bool:
    """Clear all history log entries for a user."""
    return clear_history(username)
