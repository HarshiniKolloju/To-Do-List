"""
Profile management page for SmartTodo.
Allows users to view account statistics, update emails, change passwords, and delete accounts.
"""

import streamlit as st
from datetime import datetime

from modules.json_database import get_user, update_user, delete_user, get_tasks
from modules.auth import hash_password, verify_password, logout_user
from modules.history_manager import log_activity
from utils.helpers import calculate_completion_stats
from utils.validators import validate_email, validate_password_strength
from utils.styles import inject_custom_css

# Enforce Authentication Check
if not st.session_state.get("logged_in", False):
    st.warning("🔒 Unauthorized. Please login first.")
    st.stop()

username = st.session_state.get("username")

# Inject CSS stylesheet
inject_custom_css()

st.title("👤 User Profile")
st.write("Manage your security credentials and view account metadata.")

user_info = get_user(username)
if not user_info:
    st.error("Account information not found.")
    st.stop()

# Load stats for the profile
user_tasks = get_tasks(username)
stats = calculate_completion_stats(user_tasks)

# Layout: profile info + statistics columns
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.write("### 🪪 Account Details")
    st.markdown(
        f"""
        <div style='background: rgba(255,255,255,0.02); padding: 20px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.05);'>
            <p style='margin: 0 0 10px 0;'>Username: <strong style='font-size: 1.1rem; color: #64ffda;'>{user_info.get('username')}</strong></p>
            <p style='margin: 0 0 10px 0;'>Registered Email: <strong>{user_info.get('email')}</strong></p>
            <p style='margin: 0;'>Created On: <strong>{user_info.get('created_at', 'N/A')}</strong></p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.write("### 📊 Metrics Overview")
    st.markdown(
        f"""
        <div style='background: rgba(255,255,255,0.02); padding: 20px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.05);'>
            <p style='margin: 0 0 10px 0;'>Total tasks created: <strong>{stats['total']}</strong></p>
            <p style='margin: 0 0 10px 0;'>Completed tasks: <strong style='color: #2ecc71;'>{stats['completed']}</strong></p>
            <p style='margin: 0;'>Pending items: <strong style='color: #3498db;'>{stats['pending']}</strong></p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.write("---")

# Operations grid: Update Email & Change Password
op_col1, op_col2 = st.columns(2)

with op_col1:
    st.write("### 📧 Update Email")
    with st.form("update_email_form"):
        new_email = st.text_input("New Email Address", value=user_info.get("email"))
        submit_email = st.form_submit_button("Update Email", use_container_width=True)
        
        if submit_email:
            new_email = new_email.strip()
            if not validate_email(new_email):
                st.error("Invalid email address format.")
            elif new_email.lower() == user_info.get("email").lower():
                st.info("Email is the same as the current email.")
            else:
                # Update DB
                success = update_user(username, {"email": new_email})
                if success:
                    log_activity(username, None, "User Updated", f"Updated email from '{user_info.get('email')}' to '{new_email}'")
                    st.success("Email address updated successfully.")
                    st.rerun()
                else:
                    st.error("Failed to update email address in database.")

with op_col2:
    st.write("### 🔑 Change Password")
    with st.form("change_password_form"):
        old_password = st.text_input("Current Password", type="password")
        new_password = st.text_input("New Password", type="password")
        confirm_new = st.text_input("Confirm New Password", type="password")
        submit_pwd = st.form_submit_button("Update Password", use_container_width=True)
        
        if submit_pwd:
            if not old_password or not new_password or not confirm_new:
                st.error("All fields are required.")
            elif new_password != confirm_new:
                st.error("New passwords do not match.")
            elif not verify_password(old_password, user_info["password"]):
                st.error("Incorrect current password.")
            else:
                # Password strength check
                strength_ok, strength_msg = validate_password_strength(new_password)
                if not strength_ok:
                    st.error(strength_msg)
                else:
                    # Hash and update password
                    hashed_pwd = hash_password(new_password)
                    success = update_user(username, {"password": hashed_pwd})
                    if success:
                        log_activity(username, None, "User Updated", "User changed account password.")
                        st.success("Password changed successfully.")
                    else:
                        st.error("Failed to update password in database.")

st.write("---")

# Danger Zone Section
st.write("### 🚨 Danger Zone")
st.markdown("<p style='color: #ff6b6b;'>The actions below are dangerous and cannot be reversed.</p>", unsafe_allow_html=True)

with st.container(border=True):
    col_del_text, col_del_btn = st.columns([2, 1])
    with col_del_text:
        st.write("#### Delete My Account")
        st.write("Permanently delete your profile, tasks, and history records from the system databases.")
    with col_del_btn:
        with st.popover("🗑️ Purge Account", use_container_width=True):
            st.error("⚠️ WARNING: This will permanently remove your account and all associated tasks/logs.")
            del_pwd = st.text_input("Confirm Password", type="password")
            confirm_check = st.checkbox("I understand that this action is irreversible")
            
            if st.button("Verify & Purge", type="primary", use_container_width=True):
                if not del_pwd:
                    st.error("Password verification required.")
                elif not confirm_check:
                    st.error("Please confirm you understand by checking the box.")
                elif not verify_password(del_pwd, user_info["password"]):
                    st.error("Incorrect password confirmation.")
                else:
                    # Proceed with account purge
                    success = delete_user(username)
                    if success:
                        # Clear session and logout
                        st.toast("Account deleted successfully.")
                        st.session_state["logged_in"] = False
                        st.session_state["username"] = None
                        st.session_state["user_id"] = None
                        st.session_state["user_email"] = None
                        st.rerun()
                    else:
                        st.error("Failed to delete account. Please try again.")
