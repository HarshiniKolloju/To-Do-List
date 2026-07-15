"""
UI style helper functions for injection and HTML components styling.
"""

import streamlit as st
import logging
from pathlib import Path
from config.constants import PRIORITIES, STATUSES, STYLE_CSS

logger = logging.getLogger("SmartTodo.Styles")

def load_css_file() -> str:
    """Read the style.css stylesheet safely."""
    if STYLE_CSS.exists():
        try:
            with open(STYLE_CSS, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error("Error reading style.css: %s", str(e))
    return ""

def inject_custom_css() -> None:
    """Inject custom style.css stylesheet directly into Streamlit view."""
    css_content = load_css_file()
    if css_content:
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
    else:
        # Fallback styles in case assets/style.css is not present yet or readable
        fallback_css = """
        /* Fallback Styles */
        .metric-card {
            background-color: #1e272e;
            border-radius: 10px;
            padding: 15px;
            border-left: 5px solid #3498db;
            margin-bottom: 10px;
        }
        """
        st.markdown(f"<style>{fallback_css}</style>", unsafe_allow_html=True)

def render_badge(text: str, color_hex: str, bg_color_rgba: str) -> str:
    """Generate a clean HTML badge string."""
    return f"""
    <span style="
        display: inline-block;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        color: {color_hex};
        background-color: {bg_color_rgba};
        border: 1px solid {color_hex}44;
        text-align: center;
        white-space: nowrap;
    ">{text}</span>
    """

def get_priority_badge(priority: str) -> str:
    """Get the HTML badge string for a specific priority."""
    p_info = PRIORITIES.get(priority, PRIORITIES["Low"])
    return render_badge(priority, p_info["color"], p_info["bg_color"])

def get_status_badge(status: str) -> str:
    """Get the HTML badge string for a specific status."""
    s_info = STATUSES.get(status, STATUSES["Pending"])
    return render_badge(status, s_info["color"], s_info["bg_color"])
