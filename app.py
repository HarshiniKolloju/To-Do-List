"""
Main Entry point for SmartTodo Streamlit App.
Configures pages, loads authentication states, and handles security routing.
"""

import streamlit as st
import logging
from config.config import logger
from modules.auth import init_session_state, render_auth_page, logout_user
from utils.styles import inject_custom_css

# Page Configuration
st.set_page_config(
    page_title="SmartTodo - Production Task Suite",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session states
init_session_state()

# Inject modern Custom CSS
inject_custom_css()

if st.session_state.get("logged_in", False):
    # Logged In Navigation Configuration
    pages = {
        "Main Hub": [
            st.Page("pages/Dashboard.py", title="Dashboard", icon="📊", default=True),
            st.Page("pages/Task_Manager.py", title="Task Manager", icon="📋"),
            st.Page("pages/History.py", title="History", icon="📜"),
            st.Page("pages/Analytics.py", title="Analytics", icon="📈"),
        ],
        "User Account": [
            st.Page("pages/Profile.py", title="Profile", icon="👤"),
            st.Page("pages/Settings.py", title="Settings", icon="⚙️")
        ]
    }
    
    # Custom Sidebar branding header
    st.sidebar.markdown(
        """
        <div style='display: flex; align-items: center; gap: 10px; margin-bottom: 20px;'>
            <h2 style='margin: 0; color: #64ffda;'>🎯 SmartTodo</h2>
        </div>
        """, 
        unsafe_allow_html=True
    )
    
    st.sidebar.markdown(f"Active User: **{st.session_state.get('username')}**")
    
    if st.sidebar.button("🚪 Logout", use_container_width=True, type="secondary"):
        logout_user()
        
    st.sidebar.markdown("---")
    
    # Run Navigation router
    pg = st.navigation(pages, position="sidebar")
    pg.run()
else:
    # User is not logged in: display Login and Signup interface
    render_auth_page()
