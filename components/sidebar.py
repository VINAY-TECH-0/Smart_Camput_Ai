import os
import streamlit as st
from streamlit_option_menu import option_menu
from PIL import Image

def render_sidebar():
    """Renders the custom sidebar navigation menu and user profile badge."""
    # Logo and App Name
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
    logo_path = os.path.join(assets_dir, "logo.png")
    
    with st.sidebar:
        # Display Logo
        if os.path.exists(logo_path):
            try:
                logo_img = Image.open(logo_path)
                st.image(logo_img, width=80)
            except Exception:
                pass
        
        st.markdown(
            """
            <h2 style="margin: 5px 0 20px 0; font-size: 1.5rem; font-weight: 800; background: linear-gradient(135deg, #f8fafc, #94a3b8); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                Smart Campus AI
            </h2>
            """, 
            unsafe_allow_html=True
        )
        
        # Navigation Options Menu
        options = ["Dashboard", "Students", "Faculty", "Attendance", "AI Assistant", "Analytics", "Settings"]
        icons = ["speedometer2", "people", "mortarboard", "calendar-check", "robot", "graph-up-arrow", "gear"]
        
        # Determine default index based on current session
        current_page = st.session_state.get("current_page", "Dashboard")
        default_index = options.index(current_page) if current_page in options else 0
        
        selected_page = option_menu(
            menu_title=None,
            options=options,
            icons=icons,
            menu_icon=None,
            default_index=default_index,
            styles={
                "container": {
                    "padding": "0px",
                    "background-color": "transparent"
                },
                "icon": {
                    "color": "#14b8a6",
                    "font-size": "16px"
                }, 
                "nav-link": {
                    "font-size": "14px",
                    "text-align": "left",
                    "margin": "4px 0px",
                    "color": "#94a3b8",
                    "background-color": "transparent",
                    "border-radius": "8px",
                    "transition": "all 0.15s ease"
                },
                "nav-link-selected": {
                    "background": "linear-gradient(135deg, #2563eb, #4f46e5)",
                    "color": "#ffffff",
                    "font-weight": "600"
                }
            }
        )
        
        # Set session state page
        if selected_page != current_page:
            st.session_state.current_page = selected_page
            st.rerun()
            
        # Push to bottom using container empty space
        st.markdown("<div style='height: 120px;'></div>", unsafe_allow_html=True)
        st.markdown("<hr style='border-color: rgba(255,255,255,0.08); margin: 10px 0;'/>", unsafe_allow_html=True)
        
        # Active User Info
        first_name = st.session_state.get("auth_first_name", "User")
        last_name = st.session_state.get("auth_last_name", "")
        role = st.session_state.get("auth_role", "Guest")
        
        st.markdown(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 15px; padding: 4px;">
                <div style="width: 38px; height: 38px; border-radius: 50%; background: linear-gradient(135deg, #4f46e5, #14b8a6); display: flex; align-items: center; justify-content: center; font-weight: 700; color: white;">
                    {first_name[0] if first_name else "U"}
                </div>
                <div style="overflow: hidden; text-overflow: ellipsis;">
                    <div style="font-size: 0.9rem; font-weight: 600; color: #f8fafc; line-height: 1.2;">{first_name} {last_name}</div>
                    <span style="font-size: 0.75rem; color: #14b8a6; font-weight: 500; text-transform: uppercase;">{role}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Logout Button
        if st.button("🚪 Log Out", use_container_width=True, key="sidebar_logout_btn"):
            st.session_state.logged_in = False
            st.session_state.auth_user_id = None
            st.session_state.auth_username = None
            st.session_state.auth_email = None
            st.session_state.auth_role = None
            st.session_state.auth_first_name = None
            st.session_state.auth_last_name = None
            st.session_state.current_page = "Dashboard"
            st.rerun()
            
    return selected_page
