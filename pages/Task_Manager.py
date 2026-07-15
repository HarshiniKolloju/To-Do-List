"""
Task Manager Page for SmartTodo.
Implements task CRUD, searches, category/priority filters, sorting, and inline updates.
"""

import streamlit as st
from datetime import date, datetime
import pandas as pd

from modules.json_database import get_tasks, search_tasks, filter_tasks
from modules.task_manager import create_new_task, modify_existing_task, remove_task, toggle_task_status
from config.constants import CATEGORIES, PRIORITIES
from utils.helpers import get_relative_time_string
from utils.styles import inject_custom_css, get_priority_badge, get_status_badge

# Enforce Authentication Check
if not st.session_state.get("logged_in", False):
    st.warning("🔒 Unauthorized. Please login first.")
    st.stop()

username = st.session_state.get("username")

# Inject CSS stylesheet
inject_custom_css()

st.title("📋 Task Manager")
st.write("Organize, schedule, and execute your day-to-day items.")

# ==========================================
# SIDEBAR / CONTROLS LAYER
# ==========================================
st.sidebar.header("🔍 Filter & Search")

# 1. Search query
search_query = st.sidebar.text_input("Search Tasks", placeholder="Type keywords...")

# 2. Filters
status_filter = st.sidebar.selectbox("Status", ["All", "Pending", "Completed"])
priority_filter = st.sidebar.selectbox("Priority", ["All"] + list(PRIORITIES.keys()))
category_filter = st.sidebar.selectbox("Category", ["All"] + CATEGORIES)

# 3. Sorting
sort_by = st.sidebar.selectbox(
    "Sort By",
    [
        "Due Date (Ascending)",
        "Due Date (Descending)",
        "Creation Time (Newest)",
        "Creation Time (Oldest)",
        "Priority (High to Low)",
        "Priority (Low to High)"
    ]
)

# Fetch Tasks based on Filters and Searches
if search_query:
    filtered_tasks = search_tasks(username, search_query)
else:
    filtered_tasks = get_tasks(username)

# Apply Status, Priority, Category filters
if status_filter != "All":
    filtered_tasks = [t for t in filtered_tasks if t.get("status") == status_filter]
if priority_filter != "All":
    filtered_tasks = [t for t in filtered_tasks if t.get("priority") == priority_filter]
if category_filter != "All":
    filtered_tasks = [t for t in filtered_tasks if t.get("category") == category_filter]

# Priority level lookup helper for sorting
def get_priority_num(priority_str: str) -> int:
    return PRIORITIES.get(priority_str, {}).get("priority_level", 0)

# Apply Sorting
if sort_by == "Due Date (Ascending)":
    filtered_tasks.sort(key=lambda x: x.get("due_date", ""))
elif sort_by == "Due Date (Descending)":
    filtered_tasks.sort(key=lambda x: x.get("due_date", ""), reverse=True)
elif sort_by == "Creation Time (Newest)":
    filtered_tasks.sort(key=lambda x: x.get("created_time", ""), reverse=True)
elif sort_by == "Creation Time (Oldest)":
    filtered_tasks.sort(key=lambda x: x.get("created_time", ""))
elif sort_by == "Priority (High to Low)":
    filtered_tasks.sort(key=lambda x: get_priority_num(x.get("priority", "Low")), reverse=True)
elif sort_by == "Priority (Low to High)":
    filtered_tasks.sort(key=lambda x: get_priority_num(x.get("priority", "Low")))

# ==========================================
# CREATE TASK SECTION
# ==========================================
with st.expander("➕ Add New Task", expanded=False):
    with st.form("add_task_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            new_title = st.text_input("Task Title *", placeholder="E.g., Complete project presentation")
            new_priority = st.selectbox("Priority", ["Low", "Medium", "High"], index=0)
        with col2:
            new_category = st.selectbox("Category", CATEGORIES, index=0)
            new_due_date = st.date_input("Due Date", min_value=date.today())
            
        new_description = st.text_area("Description", placeholder="E.g., Cover project architecture, metrics, and timeline.")
        submit_btn = st.form_submit_button("Save Task", use_container_width=True)
        
        if submit_btn:
            success, msg = create_new_task(
                username, 
                new_title, 
                new_description, 
                new_priority, 
                new_category, 
                new_due_date
            )
            if success:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

st.write("---")

# ==========================================
# TASKS LIST DISPLAY
# ==========================================
if not filtered_tasks:
    st.info("No tasks match the selected criteria. Create a new task above or adjust filters.")
else:
    for idx, t in enumerate(filtered_tasks):
        # Format dates nicely
        rel_time = get_relative_time_string(t.get("due_date", ""))
        is_overdue = t.get("status") == "Pending" and t.get("due_date", "") < date.today().strftime("%Y-%m-%d")
        
        # Color coding for title
        title_style = "text-decoration: line-through; color: #8892b0;" if t.get("status") == "Completed" else ""
        
        # Render a Task Card Container
        with st.container(border=True):
            cols = st.columns([0.05, 0.45, 0.3, 0.2])
            
            # 1. Toggle status check
            with cols[0]:
                check_val = t.get("status") == "Completed"
                # Using a checkbox to toggle state instantly
                checked = st.checkbox(
                    "Done", 
                    value=check_val, 
                    key=f"check_{t['id']}_{idx}", 
                    label_visibility="collapsed"
                )
                if checked != check_val:
                    toggle_task_status(username, t["id"])
                    st.rerun()
            
            # 2. Title & Description
            with cols[1]:
                st.markdown(f"<span style='font-size: 1.15rem; font-weight: 600; {title_style}'>{t['title']}</span>", unsafe_allow_html=True)
                if t.get("description"):
                    st.markdown(f"<p style='margin: 4px 0 0 0; color: #8892b0; font-size: 0.9rem;'>{t['description']}</p>", unsafe_allow_html=True)
            
            # 3. Priority and Category badges
            with cols[2]:
                badge_html = f"{get_priority_badge(t.get('priority', 'Low'))} &nbsp; {get_status_badge(t.get('status', 'Pending'))}"
                st.markdown(badge_html, unsafe_allow_html=True)
                
                # Category label
                st.markdown(f"<span style='font-size: 0.8rem; color: #64ffda; font-weight: 500;'>🏷️ {t.get('category')}</span>", unsafe_allow_html=True)
            
            # 4. Due date relative time
            with cols[3]:
                due_color = "#ff6b6b" if is_overdue else "#8892b0"
                if t.get("status") == "Completed":
                    due_color = "#2ecc71"
                    comp_time = t.get("completed_time", "")
                    if comp_time:
                        try:
                            c_dt = datetime.strptime(comp_time, "%Y-%m-%d %H:%M:%S").strftime("%b %d, %Y")
                            st.markdown(f"<div style='font-size: 0.85rem; color: {due_color}; font-weight: 500;'>Done on {c_dt}</div>", unsafe_allow_html=True)
                        except Exception:
                            st.markdown(f"<div style='font-size: 0.85rem; color: {due_color}; font-weight: 500;'>Completed</div>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<div style='font-size: 0.85rem; color: {due_color}; font-weight: 500;'>Completed</div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div style='font-size: 0.85rem; color: {due_color}; font-weight: 500;'>📅 {t.get('due_date')}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div style='font-size: 0.85rem; color: {due_color}; font-style: italic;'>{rel_time}</div>", unsafe_allow_html=True)
            
            # Edit and delete popovers
            act_cols = st.columns([0.15, 0.15, 0.7])
            with act_cols[0]:
                # Inline Edit Popover Form
                with st.popover("✏️ Edit", use_container_width=True):
                    st.write("#### Edit Task")
                    with st.form(f"edit_form_{t['id']}", clear_on_submit=False):
                        e_title = st.text_input("Title", value=t.get("title"))
                        e_desc = st.text_area("Description", value=t.get("description"))
                        
                        ecol1, ecol2 = st.columns(2)
                        with ecol1:
                            e_priority = st.selectbox("Priority", ["Low", "Medium", "High"], index=["Low", "Medium", "High"].index(t.get("priority", "Low")))
                        with ecol2:
                            e_category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(t.get("category", "Other")))
                            
                        # Parse original due date
                        try:
                            orig_due = datetime.strptime(t.get("due_date"), "%Y-%m-%d").date()
                        except Exception:
                            orig_due = date.today()
                            
                        e_due = st.date_input("Due Date", value=orig_due)
                        e_status = st.selectbox("Status", ["Pending", "Completed"], index=["Pending", "Completed"].index(t.get("status", "Pending")))
                        
                        submit_edit = st.form_submit_button("Update Task")
                        if submit_edit:
                            success, msg = modify_existing_task(
                                username,
                                t["id"],
                                e_title,
                                e_desc,
                                e_priority,
                                e_category,
                                e_due,
                                e_status
                            )
                            if success:
                                st.success(msg)
                                st.rerun()
                            else:
                                st.error(msg)
            
            with act_cols[1]:
                # Inline Delete Confirmation Popover
                with st.popover("🗑️ Delete", use_container_width=True):
                    st.warning("Are you sure? This cannot be undone.")
                    if st.button("Confirm Delete", key=f"del_{t['id']}_{idx}", type="primary", use_container_width=True):
                        success, msg = remove_task(username, t["id"])
                        if success:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)
