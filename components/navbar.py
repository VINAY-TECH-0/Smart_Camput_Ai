import streamlit as st
from datetime import datetime
from database import get_db_status

def render_navbar(page_title: str):
    """Renders a sleek page header with live database status and current date."""
    db_status = get_db_status()
    db_badge_color = "#14b8a6" if db_status["connected"] else "#f59e0b"
    db_label = db_status["type"]
    
    current_date = datetime.now().strftime("%A, %b %d, %Y")
    
    navbar_html = f"""
    <div style="display: flex; justify-content: space-between; align-items: center; padding-bottom: 20px; margin-bottom: 20px; border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
        <div>
            <h1 style="margin: 0; font-size: 1.8rem; font-weight: 800; color: #f8fafc; letter-spacing: -0.02em;">
                {page_title}
            </h1>
        </div>
        <div style="display: flex; align-items: center; gap: 16px;">
            <div style="font-size: 0.9rem; color: #94a3b8; font-weight: 500;">
                📅 {current_date}
            </div>
            <div style="display: flex; align-items: center; background: rgba(30, 41, 59, 0.5); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 20px; padding: 4px 12px; font-size: 0.8rem; font-weight: 600; color: #cbd5e1;">
                <span class="pulse-indicator" style="background-color: {db_badge_color}; box-shadow: 0 0 0 0 {db_badge_color}b3;"></span>
                Database: {db_label}
            </div>
        </div>
    </div>
    """
    st.markdown(navbar_html, unsafe_allow_html=True)
