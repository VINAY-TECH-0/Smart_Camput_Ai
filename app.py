import streamlit as st

# MUST BE FIRST STREAMLIT CALL
st.set_page_config(
    page_title="Smart Campus AI",
    page_icon="🏫",
    layout="wide",
    initial_sidebar_state="expanded"
)

import utils
import database
from services.database_service import DatabaseService

# Initialize Logger
logger = utils.get_logger("SmartCampusApp")

def main():
    # 1. Initialize DB Tables & Check Seeding
    try:
        with next(database.get_db()) as db:
            DatabaseService.seed_sample_data(db)
    except Exception as db_init_err:
        logger.error(f"Error checking/seeding database on start: {db_init_err}")
        
    # 2. Inject CSS Theme
    utils.inject_custom_css()
    
    # 3. Session Authentications check
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Dashboard"
        
    # 4. Route Screens
    if not st.session_state.logged_in:
        # Show authentication login/register page
        from auth import show_auth_page
        show_auth_page()
    else:
        # User is authenticated: Render layout
        from components.sidebar import render_sidebar
        selected_menu = render_sidebar()
        
        # Dispatch to pages
        if selected_menu == "Dashboard":
            from pages.Dashboard import show_dashboard
            show_dashboard()
        elif selected_menu == "Students":
            from pages.Students import show_students
            show_students()
        elif selected_menu == "Faculty":
            from pages.Faculty import show_faculty
            show_faculty()
        elif selected_menu == "Attendance":
            from pages.Attendance import show_attendance
            show_attendance()
        elif selected_menu == "AI Assistant":
            from pages.AI_Assistant import show_ai_assistant
            show_ai_assistant()
        elif selected_menu == "Analytics":
            from pages.Analytics import show_analytics
            show_analytics()
        elif selected_menu == "Settings":
            from pages.Settings import show_settings
            show_settings()

if __name__ == "__main__":
    main()
