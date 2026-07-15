"""
Dashboard Page for SmartTodo.
Displays key metrics, status distributions, recent activity trail, and quick action options.
"""

import streamlit as st
from datetime import date
import pandas as pd
import plotly.express as px

from modules.json_database import get_tasks, get_history
from modules.task_manager import create_new_task
from utils.helpers import get_greeting, get_formatted_now, calculate_completion_stats
from utils.styles import inject_custom_css

# Enforce Authentication Check
if not st.session_state.get("logged_in", False):
    st.warning("🔒 Unauthorized. Please login first.")
    st.stop()

username = st.session_state.get("username")

# Inject Custom Style Sheet
inject_custom_css()

# Dashboard Header
now_info = get_formatted_now()
st.markdown(
    f"""
    <div class="dashboard-header animate-fade-in">
        <h1 class="dashboard-title">{get_greeting()}, {username}! 🎯</h1>
        <div class="dashboard-subtitle">{now_info['date']} | Local Time: {now_info['time']}</div>
    </div>
    """,
    unsafe_allow_html=True
)

# Fetch user tasks and compute stats
user_tasks = get_tasks(username)
stats = calculate_completion_stats(user_tasks)

# Responsive HTML Metrics Layout
st.markdown(
    f"""
    <div class="metric-container animate-fade-in">
        <div class="metric-card total">
            <div class="metric-label">Total Tasks</div>
            <div class="metric-val">{stats['total']}</div>
            <div class="metric-desc">All tasks created</div>
        </div>
        <div class="metric-card completed">
            <div class="metric-label">Completed</div>
            <div class="metric-val">{stats['completed']}</div>
            <div class="metric-desc">{stats['pct_complete']}% completion rate</div>
        </div>
        <div class="metric-card pending">
            <div class="metric-label">Pending</div>
            <div class="metric-val">{stats['pending']}</div>
            <div class="metric-desc">{stats['pct_pending']}% remaining</div>
        </div>
        <div class="metric-card overdue">
            <div class="metric-label">Overdue</div>
            <div class="metric-val" style="color: #ff6b6b;">{stats['overdue']}</div>
            <div class="metric-desc danger">Requires attention</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# Progress Bar Section
st.write("### 📈 Completion Progress")
progress_val = float(stats["pct_complete"] / 100.0) if stats["total"] > 0 else 0.0
st.progress(progress_val, text=f"{stats['pct_complete']}% of tasks completed")

# Grid layout for Analytics & Activity
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.write("### 📊 Status Allocation")
    if stats["total"] > 0:
        # Create a Pandas DataFrame for status charts
        df = pd.DataFrame([
            {"Status": "Completed", "Count": stats["completed"]},
            {"Status": "Pending", "Count": stats["pending"]}
        ])
        
        # Don't show status counts of 0
        df = df[df["Count"] > 0]
        
        fig = px.pie(
            df, 
            values="Count", 
            names="Status",
            hole=0.4,
            color="Status",
            color_discrete_map={"Completed": "#2ecc71", "Pending": "#3498db"}
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#8892b0',
            showlegend=True,
            margin=dict(t=10, b=10, l=10, r=10),
            height=250
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No tasks recorded yet. Create a task to view the chart distribution.")

with col2:
    st.write("### 📜 Recent Activities")
    history_logs = get_history(username)[:5] # Get recent 5 logs
    if history_logs:
        for log in history_logs:
            st.markdown(
                f"""
                <div style='background: rgba(255,255,255,0.02); padding: 8px 12px; border-radius: 8px; border-left: 3px solid #64ffda; margin-bottom: 8px;'>
                    <div style='font-size: 0.8rem; color: #8892b0; display: flex; justify-content: space-between;'>
                        <span>{log['action']}</span>
                        <span>{log['timestamp']}</span>
                    </div>
                    <div style='font-size: 0.9rem; margin-top: 4px;'>{log['description']}</div>
                </div>
                """,
                unsafe_allow_html=True
            )
    else:
        st.info("No activity history logs yet.")

# Quick Actions and Add Task Section
st.write("---")
st.write("### ⚡ Quick Actions")

q_col1, q_col2, q_col3 = st.columns([1, 1, 1])

with q_col1:
    if st.button("📋 Go to Task Manager", use_container_width=True):
        st.switch_page("pages/Task_Manager.py")

with q_col2:
    if st.button("📈 Deep Analytics", use_container_width=True):
        st.switch_page("pages/Analytics.py")

with q_col3:
    # Expandable quick task builder
    with st.popover("➕ Quick Add Task", use_container_width=True):
        st.write("#### Fast Task Builder")
        with st.form("quick_add_form", clear_on_submit=True):
            q_title = st.text_input("Title", placeholder="Send weekly update report")
            q_desc = st.text_area("Description", placeholder="Include analytics report links...")
            
            form_col1, form_col2 = st.columns(2)
            with form_col1:
                q_priority = st.selectbox("Priority", ["Low", "Medium", "High"])
            with form_col2:
                q_category = st.selectbox("Category", ["Work", "Personal", "Shopping", "Health", "Finance", "Education", "Other"])
                
            q_due = st.date_input("Due Date", min_value=date.today())
            submit_quick = st.form_submit_button("Create Task", use_container_width=True)
            
            if submit_quick:
                if not q_title.strip():
                    st.error("Task title cannot be empty.")
                else:
                    success, msg = create_new_task(
                        username, 
                        q_title, 
                        q_desc, 
                        q_priority, 
                        q_category, 
                        q_due
                    )
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
