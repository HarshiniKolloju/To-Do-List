"""
Analytics Page for SmartTodo.
Processes task metadata using pandas and presents visual breakdowns (Plotly pie, bar, line charts).
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

from modules.json_database import get_tasks
from utils.helpers import calculate_completion_stats
from utils.styles import inject_custom_css

# Enforce Authentication Check
if not st.session_state.get("logged_in", False):
    st.warning("🔒 Unauthorized. Please login first.")
    st.stop()

username = st.session_state.get("username")

# Inject CSS stylesheet
inject_custom_css()

st.title("📈 Detailed Analytics")
st.write("Understand your task productivity with visual breakdowns.")

# Retrieve tasks
user_tasks = get_tasks(username)

if not user_tasks:
    st.info("No tasks recorded yet. Create some tasks in the Task Manager to unlock productivity analytics!")
else:
    # 1. Prepare Pandas DataFrame
    df = pd.DataFrame(user_tasks)
    
    # 2. Key calculations using Helper
    stats = calculate_completion_stats(user_tasks)
    
    # Metric metrics display row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Tasks Completed", f"{stats['completed']}/{stats['total']}", f"+{stats['pct_complete']}%")
    with col2:
        st.metric("Pending Tasks", f"{stats['pending']}", f"-{stats['pct_pending']}%", delta_color="inverse")
    with col3:
        st.metric("Overdue Tasks", f"{stats['overdue']}", delta_color="off")
    with col4:
        rate_label = "Productive Status"
        if stats["pct_complete"] >= 80.0:
            status_desc = "Excellent 🚀"
        elif stats["pct_complete"] >= 50.0:
            status_desc = "Good Progress 👍"
        else:
            status_desc = "Needs Focus 🎯"
        st.metric(rate_label, status_desc, delta_color="off")
        
    st.write("---")
    
    # 3. Chart Layout Grid 1
    row1_col1, row1_col2 = st.columns(2)
    
    with row1_col1:
        st.write("### 🎯 Task Status Breakdown")
        status_counts = df["status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        
        fig_status = px.pie(
            status_counts,
            values="Count",
            names="Status",
            color="Status",
            color_discrete_map={"Completed": "#2ecc71", "Pending": "#3498db"},
            hole=0.4
        )
        fig_status.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#8892b0',
            height=280
        )
        st.plotly_chart(fig_status, use_container_width=True)
        
    with row1_col2:
        st.write("### 🔥 Priority Allocation")
        priority_counts = df["priority"].value_counts().reset_index()
        priority_counts.columns = ["Priority", "Count"]
        
        # Order priorities logically
        priority_order = ["Low", "Medium", "High"]
        priority_counts["Priority"] = pd.Categorical(priority_counts["Priority"], categories=priority_order, ordered=True)
        priority_counts = priority_counts.sort_values("Priority")
        
        fig_priority = px.bar(
            priority_counts,
            x="Priority",
            y="Count",
            color="Priority",
            color_discrete_map={"Low": "#2ecc71", "Medium": "#f1c40f", "High": "#e74c3c"}
        )
        fig_priority.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#8892b0',
            xaxis_title="",
            yaxis_title="Task Count",
            height=280,
            showlegend=False
        )
        st.plotly_chart(fig_priority, use_container_width=True)
        
    st.write("---")
    
    # 4. Chart Layout Grid 2
    row2_col1, row2_col2 = st.columns(2)
    
    with row2_col1:
        st.write("### 🏷️ Category Spread")
        category_counts = df["category"].value_counts().reset_index()
        category_counts.columns = ["Category", "Count"]
        
        fig_cat = px.bar(
            category_counts,
            y="Category",
            x="Count",
            orientation="h",
            color="Category",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_cat.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#8892b0',
            xaxis_title="Count",
            yaxis_title="",
            height=300,
            showlegend=False
        )
        st.plotly_chart(fig_cat, use_container_width=True)
        
    with row2_col2:
        st.write("### 📈 Task Creation Frequency")
        
        # Convert created_time to Pandas Datetime and extract date
        df["date_created"] = pd.to_datetime(df["created_time"]).dt.date
        date_counts = df.groupby("date_created").size().reset_index(name="Tasks Created")
        date_counts = date_counts.sort_values("date_created")
        
        fig_line = px.line(
            date_counts,
            x="date_created",
            y="Tasks Created",
            markers=True,
            line_shape="linear"
        )
        fig_line.update_traces(line_color="#64ffda", marker=dict(size=8, color="#0a192f", line=dict(color="#64ffda", width=2)))
        fig_line.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#8892b0',
            xaxis_title="Date",
            yaxis_title="Tasks",
            height=300
        )
        st.plotly_chart(fig_line, use_container_width=True)
        
    # 5. Tabular View for detailed overview
    st.write("---")
    st.write("### 📅 Periodical Performance Statistics")
    
    # We aggregate counts per category to showcase a pandas pivot or aggregation
    agg_df = df.groupby(["category", "status"]).size().unstack(fill_value=0).reset_index()
    # Add totals column
    if "Completed" not in agg_df.columns:
        agg_df["Completed"] = 0
    if "Pending" not in agg_df.columns:
        agg_df["Pending"] = 0
        
    agg_df["Total Tasks"] = agg_df["Completed"] + agg_df["Pending"]
    agg_df["Completion Rate (%)"] = agg_df.apply(
        lambda r: round((r["Completed"] / r["Total Tasks"]) * 100, 1) if r["Total Tasks"] > 0 else 0.0,
        axis=1
    )
    
    # Format column titles
    agg_df.columns = ["Category", "Completed Tasks", "Pending Tasks", "Total Tasks", "Completion Rate (%)"]
    
    st.dataframe(agg_df, use_container_width=True, hide_index=True)
