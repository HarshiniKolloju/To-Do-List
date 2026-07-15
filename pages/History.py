"""
History Page for SmartTodo.
Displays activity logs, search & filter functions, exports CSV/JSON files, and clears history.
"""

import streamlit as st
import json
import pandas as pd
from datetime import datetime

from modules.json_database import get_history, search_history, filter_history, clear_history
from utils.styles import inject_custom_css

# Enforce Authentication Check
if not st.session_state.get("logged_in", False):
    st.warning("🔒 Unauthorized. Please login first.")
    st.stop()

username = st.session_state.get("username")

# Inject CSS styles
inject_custom_css()

st.title("📜 Activity History")
st.write("Keep track of security and task modification logs in real-time.")

# ==========================================
# SIDEBAR CONTROLS
# ==========================================
st.sidebar.header("🔍 Filter History")

# 1. Search query
search_query = st.sidebar.text_input("Search Logs", placeholder="Search actions...")

# 2. Action filter
actions_list = [
    "All",
    "Registration",
    "Login",
    "Logout",
    "Task Created",
    "Task Updated",
    "Task Deleted",
    "Task Completed",
    "Task Reopened"
]
action_filter = st.sidebar.selectbox("Action Type", actions_list)

# 3. Sort Order
sort_order = st.sidebar.selectbox("Sort Order", ["Newest First", "Oldest First"])

# Fetch History
if search_query:
    history_logs = search_history(username, search_query)
else:
    history_logs = get_history(username)

# Filter by action type
if action_filter != "All":
    history_logs = [h for h in history_logs if h.get("action") == action_filter]

# Apply sorting order
if sort_order == "Oldest First":
    history_logs = sorted(history_logs, key=lambda x: x.get("timestamp", ""))
else:
    history_logs = sorted(history_logs, key=lambda x: x.get("timestamp", ""), reverse=True)

# ==========================================
# ACTIONS PANEL (EXPORT & PURGE)
# ==========================================
col1, col2, col3 = st.columns([1, 1, 1])

# Convert logs to DataFrame for export operations
if history_logs:
    df_history = pd.DataFrame(history_logs)
    # Remove user-sensitive information from public export if required
    # (Here we keep it but format column naming nicely)
    df_export = df_history.copy()
    df_export.columns = [c.upper().replace('_', ' ') for c in df_export.columns]
    
    # 1. Export CSV Button
    csv_data = df_export.to_csv(index=False).encode("utf-8")
    with col1:
        st.download_button(
            label="📥 Export to CSV",
            data=csv_data,
            file_name=f"smarttodo_history_{username}_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
        
    # 2. Export JSON Button
    json_data = json.dumps(history_logs, indent=4, ensure_ascii=False).encode("utf-8")
    with col2:
        st.download_button(
            label="📥 Export to JSON",
            data=json_data,
            file_name=f"smarttodo_history_{username}_{datetime.now().strftime('%Y%m%d')}.json",
            mime="application/json",
            use_container_width=True
        )
else:
    with col1:
        st.button("📥 Export to CSV", disabled=True, use_container_width=True)
    with col2:
        st.button("📥 Export to JSON", disabled=True, use_container_width=True)

with col3:
    # 3. Clear logs confirmation popover
    with st.popover("🗑️ Clear History", use_container_width=True):
        st.warning("⚠️ This action is irreversible. All activity logs will be permanently deleted.")
        if st.button("Confirm Clear", key="clear_hist_btn", type="primary", use_container_width=True):
            success = clear_history(username)
            if success:
                st.success("Activity history cleared successfully.")
                st.rerun()
            else:
                st.error("Failed to clear history database.")

st.write("---")

# ==========================================
# HISTORY TABLE / DISPLAY LOOP
# ==========================================
if not history_logs:
    st.info("No activity logs matched your current filters.")
else:
    for idx, log in enumerate(history_logs):
        # Color code border based on actions type
        border_color = "#3498db" # Blue default
        action = log.get("action", "")
        
        if "Created" in action:
            border_color = "#64ffda" # Cyan/Mint
        elif "Completed" in action:
            border_color = "#2ecc71" # Green
        elif "Deleted" in action:
            border_color = "#e74c3c" # Red
        elif "Login" in action or "Logout" in action or "Registration" in action:
            border_color = "#9b59b6" # Purple
            
        st.markdown(
            f"""
            <div style='background: rgba(255, 255, 255, 0.02); 
                        border: 1px solid rgba(255, 255, 255, 0.05); 
                        border-left: 4px solid {border_color}; 
                        border-radius: 12px; 
                        padding: 1rem; 
                        margin-bottom: 0.75rem;
                        display: flex;
                        justify-content: space-between;
                        align-items: center;
                        flex-wrap: wrap;
                        gap: 10px;'>
                <div style='flex: 1; min-width: 250px;'>
                    <div style='display: flex; align-items: center; gap: 8px; margin-bottom: 4px;'>
                        <span style='font-size: 0.85rem; font-weight: 600; text-transform: uppercase; color: {border_color};'>{log['action']}</span>
                        <span style='font-size: 0.8rem; color: #8892b0;'>• ID: {log.get('task_id', 'N/A')[:8] if log.get('task_id') else 'N/A'}</span>
                    </div>
                    <div style='font-size: 1rem; color: #f5f6fa;'>{log['description']}</div>
                </div>
                <div style='font-size: 0.85rem; color: #8892b0; text-align: right;'>
                    ⏰ {log['timestamp']}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
