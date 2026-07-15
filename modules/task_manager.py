"""
Task Manager business logic for SmartTodo.
Coordinates validation and saves task data while logging actions to the history module.
"""

import logging
import uuid
from datetime import datetime, date
from typing import Dict, Any, List, Optional, Tuple

from modules.json_database import (
    save_task, 
    update_task, 
    delete_task, 
    get_task, 
    get_tasks
)
from modules.history_manager import log_activity
from utils.validators import validate_due_date

logger = logging.getLogger("SmartTodo.TaskManager")

def create_new_task(
    username: str, 
    title: str, 
    description: str, 
    priority: str, 
    category: str, 
    due_date: date
) -> Tuple[bool, str]:
    """Create a new task under username with validation checks."""
    title = title.strip()
    description = description.strip()
    
    if not title:
        return False, "Task title is required."
        
    # Due date validation
    date_ok, date_msg = validate_due_date(due_date)
    if not date_ok:
        return False, date_msg
        
    # Check for duplicates in user tasks
    user_tasks = get_tasks(username)
    for t in user_tasks:
        if t.get("title", "").strip().lower() == title.lower():
            return False, "A task with this title already exists."
            
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    task_id = str(uuid.uuid4())
    
    task_data = {
        "id": task_id,
        "title": title,
        "description": description,
        "priority": priority,
        "category": category,
        "due_date": due_date.strftime("%Y-%m-%d"),
        "status": "Pending",
        "created_time": now_str,
        "updated_time": now_str,
        "completed_time": ""
    }
    
    success = save_task(username, task_data)
    if success:
        log_activity(
            username, 
            task_id, 
            "Task Created", 
            f"Created task '{title}' with priority '{priority}' and category '{category}'."
        )
        return True, "Task created successfully."
    else:
        return False, "Could not save task to database."

def modify_existing_task(
    username: str, 
    task_id: str, 
    title: str, 
    description: str, 
    priority: str, 
    category: str, 
    due_date: date,
    status: str
) -> Tuple[bool, str]:
    """Update details of an existing task."""
    title = title.strip()
    description = description.strip()
    
    if not title:
        return False, "Task title is required."
        
    # Fetch original task
    original_task = get_task(task_id)
    if not original_task or original_task.get("username", "").lower() != username.lower():
        return False, "Task not found."
        
    # Check duplicate titles (excluding this task itself)
    user_tasks = get_tasks(username)
    for t in user_tasks:
        if t["id"] != task_id and t.get("title", "").strip().lower() == title.lower():
            return False, "Another task with this title already exists."
            
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    completed_time = original_task.get("completed_time", "")
    if status == "Completed" and original_task.get("status") != "Completed":
        completed_time = now_str
    elif status == "Pending":
        completed_time = ""
        
    updated_data = {
        "title": title,
        "description": description,
        "priority": priority,
        "category": category,
        "due_date": due_date.strftime("%Y-%m-%d"),
        "status": status,
        "updated_time": now_str,
        "completed_time": completed_time
    }
    
    success = update_task(username, task_id, updated_data)
    if success:
        # Compare and log changes
        changes = []
        if original_task.get("title") != title:
            changes.append(f"title changed to '{title}'")
        if original_task.get("status") != status:
            changes.append(f"status set to '{status}'")
            action = "Task Completed" if status == "Completed" else "Task Reopened"
            log_activity(username, task_id, action, f"Task '{title}' marked as {status}.")
        if original_task.get("priority") != priority:
            changes.append(f"priority changed to '{priority}'")
        if original_task.get("category") != category:
            changes.append(f"category changed to '{category}'")
            
        if changes and status == original_task.get("status"):
            # Only log basic update if status change was not already logged
            log_activity(username, task_id, "Task Updated", f"Updated task '{title}': {', '.join(changes)}.")
            
        return True, "Task updated successfully."
    return False, "Failed to update task in database."

def remove_task(username: str, task_id: str) -> Tuple[bool, str]:
    """Delete a task and log the removal."""
    task = get_task(task_id)
    if not task or task.get("username", "").lower() != username.lower():
        return False, "Task not found or unauthorized."
        
    success = delete_task(username, task_id)
    if success:
        log_activity(username, task_id, "Task Deleted", f"Deleted task '{task.get('title')}'")
        return True, "Task deleted successfully."
    return False, "Could not delete task from database."

def toggle_task_status(username: str, task_id: str) -> Tuple[bool, str]:
    """Toggle a task's state between Completed and Pending."""
    task = get_task(task_id)
    if not task or task.get("username", "").lower() != username.lower():
        return False, "Task not found."
        
    new_status = "Completed" if task.get("status") == "Pending" else "Pending"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    completed_time = now_str if new_status == "Completed" else ""
    
    updated_data = {
        "status": new_status,
        "updated_time": now_str,
        "completed_time": completed_time
    }
    
    success = update_task(username, task_id, updated_data)
    if success:
        action = "Task Completed" if new_status == "Completed" else "Task Reopened"
        log_activity(username, task_id, action, f"Task '{task.get('title')}' marked as {new_status}.")
        return True, f"Task marked as {new_status}."
    return False, "Failed to toggle task status."
