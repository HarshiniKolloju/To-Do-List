"""
JSON Database management layer for SmartTodo.
Implements robust, thread-safe, atomic file operations with file locking using thread locks,
and provides database access and query functions.
"""

import os
import json
import logging
import threading
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid

from config.constants import USERS_DB, TASKS_DB, HISTORY_DB

logger = logging.getLogger("SmartTodo.Database")

# Create a global lock for database operations to ensure thread-safety in multi-threaded Streamlit environment
_db_lock = threading.Lock()

def _initialize_db_file(file_path: Path, default_content: Any = None) -> None:
    """Initialize a JSON database file with default empty structure if it does not exist or is empty."""
    if default_content is None:
        default_content = []
        
    if not file_path.exists() or file_path.stat().st_size == 0:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            temp_file = file_path.with_suffix(".tmp")
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(default_content, f, indent=4, ensure_ascii=False)
            os.replace(temp_file, file_path)
            logger.info("Initialized database file: %s", file_path.name)
        except Exception as e:
            logger.error("Failed to initialize database file %s: %s", file_path.name, str(e))
            raise

def initialize_databases() -> None:
    """Ensure all database JSON files exist and are correctly structured."""
    with _db_lock:
        _initialize_db_file(USERS_DB, [])
        _initialize_db_file(TASKS_DB, [])
        _initialize_db_file(HISTORY_DB, [])

# Initialize databases immediately
initialize_databases()

def _read_json(file_path: Path) -> List[Dict[str, Any]]:
    """Thread-safe read of a JSON file."""
    with _db_lock:
        if not file_path.exists():
            return []
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            logger.warning("Corrupted JSON detected in %s. Resetting file.", file_path.name)
            # Backup corrupted file
            backup_path = file_path.with_suffix(f".corrupted-{datetime.now().strftime('%Y%m%d%H%M%S')}")
            try:
                if file_path.exists():
                    os.rename(file_path, backup_path)
            except Exception:
                pass
            
            # Recreate empty structure
            default_val: List[Any] = []
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(default_val, f, indent=4)
            return []
        except Exception as e:
            logger.error("Error reading JSON from %s: %s", file_path, str(e))
            return []

def _write_json(file_path: Path, data: List[Dict[str, Any]]) -> bool:
    """Thread-safe and atomic write of a JSON file to prevent database corruption."""
    with _db_lock:
        temp_file = file_path.with_suffix(".tmp")
        try:
            # Write to a temporary file first
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            # Atomic rename (replaces target file instantly)
            os.replace(temp_file, file_path)
            return True
        except Exception as e:
            logger.error("Error writing JSON to %s: %s", file_path, str(e))
            if temp_file.exists():
                try:
                    os.remove(temp_file)
                except Exception:
                    pass
            return False

# ==========================================
# RETRIEVAL LAYER: USERS
# ==========================================

def get_all_users() -> List[Dict[str, Any]]:
    """Retrieve all users registered in the system."""
    return _read_json(USERS_DB)

def get_user(username_or_email: str) -> Optional[Dict[str, Any]]:
    """Retrieve a single user profile matching either username or email (case-insensitive)."""
    users = get_all_users()
    search_term = username_or_email.lower().strip()
    for user in users:
        if user["username"].lower() == search_term or user["email"].lower() == search_term:
            return user
    return None

def save_user(user_data: Dict[str, Any]) -> bool:
    """Register a new user into the database."""
    users = get_all_users()
    # Double check username/email unique constraint
    for u in users:
        if u["username"].lower() == user_data["username"].lower():
            logger.warning("Attempted duplicate username registration: %s", user_data["username"])
            return False
        if u["email"].lower() == user_data["email"].lower():
            logger.warning("Attempted duplicate email registration: %s", user_data["email"])
            return False
            
    users.append(user_data)
    success = _write_json(USERS_DB, users)
    if success:
        logger.info("New user successfully registered: %s", user_data["username"])
    return success

def update_user(username: str, updated_user_data: Dict[str, Any]) -> bool:
    """Update user information in the database."""
    users = get_all_users()
    for i, u in enumerate(users):
        if u["username"].lower() == username.lower():
            # Update values while preserving fields
            for key, val in updated_user_data.items():
                u[key] = val
            success = _write_json(USERS_DB, users)
            if success:
                logger.info("User details updated for username: %s", username)
            return success
    return False

def delete_user(username: str) -> bool:
    """Delete a user account and purge all their related tasks and history."""
    users = get_all_users()
    original_len = len(users)
    users = [u for u in users if u["username"].lower() != username.lower()]
    
    if len(users) == original_len:
        return False
        
    success = _write_json(USERS_DB, users)
    if success:
        logger.info("Purging all data for deleted user: %s", username)
        # Purge tasks
        all_tasks = _read_json(TASKS_DB)
        filtered_tasks = [t for t in all_tasks if t.get("username", "").lower() != username.lower()]
        _write_json(TASKS_DB, filtered_tasks)
        
        # Purge history
        all_history = _read_json(HISTORY_DB)
        filtered_history = [h for h in all_history if h.get("username", "").lower() != username.lower()]
        _write_json(HISTORY_DB, filtered_history)
        
    return success

# ==========================================
# RETRIEVAL LAYER: TASKS
# ==========================================

def get_tasks(username: str) -> List[Dict[str, Any]]:
    """Retrieve all tasks belonging to a specific user."""
    all_tasks = _read_json(TASKS_DB)
    return [task for task in all_tasks if task.get("username", "").lower() == username.lower()]

def get_task(task_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve a single task by its unique ID."""
    all_tasks = _read_json(TASKS_DB)
    for task in all_tasks:
        if task["id"] == task_id:
            return task
    return None

def get_completed_tasks(username: str) -> List[Dict[str, Any]]:
    """Retrieve only completed tasks for a user."""
    tasks = get_tasks(username)
    return [task for task in tasks if task.get("status") == "Completed"]

def get_pending_tasks(username: str) -> List[Dict[str, Any]]:
    """Retrieve only pending tasks for a user."""
    tasks = get_tasks(username)
    return [task for task in tasks if task.get("status") == "Pending"]

def save_task(username: str, task_data: Dict[str, Any]) -> bool:
    """Create and append a new task for the given user."""
    all_tasks = _read_json(TASKS_DB)
    
    # Check for duplicates (same title and username to prevent exact duplicates)
    for t in all_tasks:
        if (t.get("username", "").lower() == username.lower() and 
            t.get("title", "").strip().lower() == task_data.get("title", "").strip().lower()):
            logger.warning("Duplicate task insertion prevented: %s", task_data.get("title"))
            return False
            
    task_data["username"] = username
    all_tasks.append(task_data)
    success = _write_json(TASKS_DB, all_tasks)
    if success:
        logger.info("Saved new task: %s for %s", task_data["id"], username)
    return success

def update_task(username: str, task_id: str, updated_data: Dict[str, Any]) -> bool:
    """Update elements of a specific task."""
    all_tasks = _read_json(TASKS_DB)
    for i, t in enumerate(all_tasks):
        if t["id"] == task_id and t.get("username", "").lower() == username.lower():
            # Update fields
            for key, val in updated_data.items():
                t[key] = val
            success = _write_json(TASKS_DB, all_tasks)
            if success:
                logger.info("Updated task: %s for %s", task_id, username)
            return success
    return False

def delete_task(username: str, task_id: str) -> bool:
    """Remove a task from the database."""
    all_tasks = _read_json(TASKS_DB)
    original_len = len(all_tasks)
    all_tasks = [t for t in all_tasks if not (t["id"] == task_id and t.get("username", "").lower() == username.lower())]
    
    if len(all_tasks) == original_len:
        return False
        
    success = _write_json(TASKS_DB, all_tasks)
    if success:
        logger.info("Deleted task: %s for %s", task_id, username)
    return success

def search_tasks(username: str, query: str) -> List[Dict[str, Any]]:
    """Search user tasks matching a keyword in either title or description (case-insensitive)."""
    tasks = get_tasks(username)
    if not query:
        return tasks
    query = query.lower().strip()
    return [
        t for t in tasks 
        if query in t.get("title", "").lower() or query in t.get("description", "").lower()
    ]

def filter_tasks(
    username: str, 
    status: Optional[str] = None, 
    priority: Optional[str] = None, 
    category: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Filter user tasks based on status, priority, and/or category."""
    tasks = get_tasks(username)
    if status and status != "All":
        tasks = [t for t in tasks if t.get("status") == status]
    if priority and priority != "All":
        tasks = [t for t in tasks if t.get("priority") == priority]
    if category and category != "All":
        tasks = [t for t in tasks if t.get("category") == category]
    return tasks

# ==========================================
# RETRIEVAL LAYER: HISTORY
# ==========================================

def get_history(username: str) -> List[Dict[str, Any]]:
    """Retrieve the activity history log for a specific user, sorted from newest to oldest."""
    all_history = _read_json(HISTORY_DB)
    user_history = [h for h in all_history if h.get("username", "").lower() == username.lower()]
    # Sort by timestamp desc
    return sorted(user_history, key=lambda x: x.get("timestamp", ""), reverse=True)

def save_history(username: str, task_id: Optional[str], action: str, description: str) -> bool:
    """Log a user activity event in history."""
    all_history = _read_json(HISTORY_DB)
    history_record = {
        "id": str(uuid.uuid4()),
        "task_id": task_id or "",
        "action": action,
        "description": description,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "username": username
    }
    all_history.append(history_record)
    return _write_json(HISTORY_DB, all_history)

def search_history(username: str, query: str) -> List[Dict[str, Any]]:
    """Search user history entries matching a query in the action or description."""
    history = get_history(username)
    if not query:
        return history
    query = query.lower().strip()
    return [
        h for h in history 
        if query in h.get("action", "").lower() or query in h.get("description", "").lower()
    ]

def filter_history(username: str, action: Optional[str] = None) -> List[Dict[str, Any]]:
    """Filter user history records based on action type."""
    history = get_history(username)
    if action and action != "All":
        history = [h for h in history if h.get("action") == action]
    return history

def clear_history(username: str) -> bool:
    """Clear all history items associated with a user."""
    all_history = _read_json(HISTORY_DB)
    filtered = [h for h in all_history if h.get("username", "").lower() != username.lower()]
    success = _write_json(HISTORY_DB, filtered)
    if success:
        logger.info("Cleared activity logs for user: %s", username)
    return success

# ==========================================
# RETRIEVAL LAYER: BULK DB ACTIONS
# ==========================================

def get_raw_database() -> Dict[str, List[Dict[str, Any]]]:
    """Retrieve full database dictionary (useful for exports)."""
    return {
        "users": _read_json(USERS_DB),
        "tasks": _read_json(TASKS_DB),
        "history": _read_json(HISTORY_DB)
    }

def restore_raw_database(data: Dict[str, List[Dict[str, Any]]]) -> bool:
    """Restore database from raw dictionary (useful for imports)."""
    try:
        users = data.get("users", [])
        tasks = data.get("tasks", [])
        history = data.get("history", [])
        
        # Validate structures briefly
        if not isinstance(users, list) or not isinstance(tasks, list) or not isinstance(history, list):
            raise ValueError("Invalid format structure")
            
        success_users = _write_json(USERS_DB, users)
        success_tasks = _write_json(TASKS_DB, tasks)
        success_history = _write_json(HISTORY_DB, history)
        
        return success_users and success_tasks and success_history
    except Exception as e:
        logger.error("Failed to restore raw database: %s", str(e))
        return False

def reset_all_database_data() -> bool:
    """Hard reset database files to empty arrays."""
    success_users = _write_json(USERS_DB, [])
    success_tasks = _write_json(TASKS_DB, [])
    success_history = _write_json(HISTORY_DB, [])
    return success_users and success_tasks and success_history
