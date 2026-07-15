"""
Settings page for SmartTodo.
Manages theme settings, data exports, backups, restorations, and complete resets.
"""

import streamlit as st
import json
import logging
from datetime import datetime

from modules.json_database import get_raw_database, restore_raw_database, reset_all_database_data
from modules.history_manager import log_activity
from utils.styles import inject_custom_css

logger = logging.getLogger("SmartTodo.Settings")

# Enforce Authentication Check
if not st.session_state.get("logged_in", False):
    st.warning("🔒 Unauthorized. Please login first.")
    st.stop()

username = st.session_state.get("username")

# Inject CSS stylesheet
inject_custom_css()

st.title("⚙️ Application Settings")
st.write("Configure visual preferences and backup your data.")

# ==========================================
# 1. THEME SETTINGS
# ==========================================
st.write("### 🎨 Theme Customization")

current_theme = st.session_state.get("theme", "dark")
theme_options = ["dark", "light"]
theme_index = theme_options.index(current_theme)

selected_theme = st.selectbox(
    "Select App Theme",
    ["Dark Mode (Recommended)", "Light Mode"],
    index=theme_index,
    help="Change the theme color preferences for dashboard metrics and elements."
)

new_theme = "dark" if "Dark" in selected_theme else "light"

if new_theme != current_theme:
    st.session_state["theme"] = new_theme
    log_activity(username, None, "Settings Updated", f"User toggled theme to {new_theme}.")
    st.success(f"Theme switched to {new_theme}. Applying changes...")
    st.rerun()

# Apply CSS overrides dynamically if Light Theme is active
if new_theme == "light":
    st.markdown(
        """
        <style>
        /* Force light theme elements */
        .stApp {
            background-color: #f8fafc !important;
            color: #0f172a !important;
        }
        div[data-testid="stSidebar"] {
            background-color: #f1f5f9 !important;
        }
        div[data-testid="stForm"] {
            background: #ffffff !important;
            border: 1px solid #cbd5e1 !important;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1) !important;
        }
        .metric-card {
            background: #ffffff !important;
            border: 1px solid #e2e8f0 !important;
            color: #0f172a !important;
        }
        .metric-val {
            color: #0f172a !important;
        }
        .metric-label {
            color: #64748b !important;
        }
        .todo-row {
            background: #ffffff !important;
            border: 1px solid #cbd5e1 !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

st.write("---")

# ==========================================
# 2. BACKUP & RESTORE
# ==========================================
st.write("### 💾 Backup and Restoration")

col1, col2 = st.columns(2)

with col1:
    st.write("#### Export Database")
    st.write("Download a complete snapshot of all users, tasks, and history records as a JSON backup file.")
    
    try:
        db_raw = get_raw_database()
        db_json_bytes = json.dumps(db_raw, indent=4, ensure_ascii=False).encode("utf-8")
        
        st.download_button(
            label="📥 Download JSON Backup",
            data=db_json_bytes,
            file_name=f"smarttodo_full_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )
    except Exception as e:
        st.error(f"Error preparing export data: {e}")

with col2:
    st.write("#### Import Database")
    st.write("Restore your tasks, history logs, and users from an existing JSON backup file.")
    
    uploaded_file = st.file_uploader("Upload JSON Backup File", type=["json"])
    if uploaded_file is not None:
        try:
            backup_data = json.load(uploaded_file)
            
            # Simple validation check on keys
            required_keys = ["users", "tasks", "history"]
            if not all(key in backup_data for key in required_keys):
                st.error("Invalid backup file format. Must contain users, tasks, and history logs.")
            else:
                if st.button("Confirm Database Import", type="primary", use_container_width=True):
                    success = restore_raw_database(backup_data)
                    if success:
                        log_activity(username, None, "Restore JSON", "Full database restoration completed from JSON upload.")
                        st.success("Database restored successfully! Reloading page...")
                        st.rerun()
                    else:
                        st.error("Failed to restore databases from backup file.")
        except json.JSONDecodeError:
            st.error("File is not a valid JSON file.")
        except Exception as e:
            st.error(f"Unexpected error loading backup: {e}")

st.write("---")

# ==========================================
# 3. RESET OPERATIONS
# ==========================================
st.write("### 🚨 System Reset")
st.markdown("<p style='color: #ff6b6b;'>Clearing data will log you out and delete all tasks, history, and user profiles.</p>", unsafe_allow_html=True)

with st.container(border=True):
    col_reset_text, col_reset_btn = st.columns([2, 1])
    with col_reset_text:
        st.write("#### Hard Reset Database")
        st.write("Deletes all user accounts, tasks, and historical logs. Resets the database to a blank state.")
    with col_reset_btn:
        with st.popover("⚠️ Factory Reset", use_container_width=True):
            st.error("Are you absolutely sure? This deletes ALL profiles, tasks, and history records instantly.")
            
            confirm_phrase = st.text_input("Type 'RESET ALL DATA' to confirm:")
            
            if st.button("Purge Database", type="primary", use_container_width=True):
                if confirm_phrase == "RESET ALL DATA":
                    success = reset_all_database_data()
                    if success:
                        st.toast("System database wiped.")
                        # Clear session and logout
                        st.session_state["logged_in"] = False
                        st.session_state["username"] = None
                        st.session_state["user_id"] = None
                        st.session_state["user_email"] = None
                        st.rerun()
                    else:
                        st.error("Failed to reset databases.")
                else:
                    st.error("Confirmation string does not match.")
