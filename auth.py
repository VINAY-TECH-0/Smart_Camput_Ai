import streamlit as st
from services.auth_service import AuthService
from database import get_db
import config
import utils

logger = utils.get_logger("AuthUI")

def show_auth_page():
    """Renders the centered Login / Register page using glassmorphism styling."""
    # Custom Page Title centered
    st.markdown(
        """
        <div style="text-align: center; margin-top: 50px; margin-bottom: 30px;">
            <h1 style="font-size: 2.8rem; font-weight: 800; background: linear-gradient(135deg, #2563eb, #14b8a6); -webkit-background-clip: text; -webkit-text-fill-color: transparent; letter-spacing: -0.04em; margin-bottom: 8px;">
                Smart Campus AI
            </h1>
            <p style="color: #94a3b8; font-size: 1.1rem; max-width: 500px; margin: 0 auto;">
                Next-generation administrative dashboard integrated with advanced AI features.
            </p>
        </div>
        """, 
        unsafe_allow_html=True
    )
    
    # Outer layout container
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        # Styled tabs
        tab_selected = st.tabs(["🔐 Sign In", "📝 Create Account"])
        
        # --- TAB 1: SIGN IN ---
        with tab_selected[0]:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Sign In</h3>", unsafe_allow_html=True)
            
            with st.form("login_form", clear_on_submit=False):
                username_input = st.text_input("Username or Email", placeholder="e.g. admin or admin@campus.edu")
                password_input = st.text_input("Password", type="password", placeholder="••••••••")
                
                col_left, col_right = st.columns(2)
                with col_left:
                    remember_me = st.checkbox("Remember me", value=True)
                with col_right:
                    forgot_pwd = st.checkbox("Forgot password?", value=False)
                
                # Check forgot password checkbox action
                if forgot_pwd:
                    st.info("💡 Forgot your password? Please contact your Campus System Administrator at admin@campus.edu to request a secure reset link.")
                    
                login_submitted = st.form_submit_button("Sign In")
                
                if login_submitted:
                    if not username_input or not password_input:
                        st.error("⚠️ Please fill in all credentials.")
                    else:
                        with next(get_db()) as db:
                            user, msg = AuthService.login_user(db, username_input.strip(), password_input)
                            if user:
                                st.session_state.logged_in = True
                                st.session_state.auth_user_id = user.id
                                st.session_state.auth_username = user.username
                                st.session_state.auth_email = user.email
                                st.session_state.auth_role = user.role
                                st.session_state.auth_first_name = user.first_name
                                st.session_state.auth_last_name = user.last_name
                                st.session_state.current_page = "Dashboard"
                                
                                st.success("🎉 Sign-in successful! Redirecting...")
                                st.rerun()
                            else:
                                st.error(f"❌ {msg}")
            st.markdown('</div>', unsafe_allow_html=True)
            
        # --- TAB 2: REGISTER ---
        with tab_selected[1]:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Register Account</h3>", unsafe_allow_html=True)
            
            with st.form("register_form", clear_on_submit=False):
                # Personal info
                col_fname, col_lname = st.columns(2)
                with col_fname:
                    first_name = st.text_input("First Name*", placeholder="John")
                with col_lname:
                    last_name = st.text_input("Last Name*", placeholder="Doe")
                
                username = st.text_input("Username*", placeholder="johndoe")
                email = st.text_input("Email*", placeholder="john.doe@campus.edu")
                phone = st.text_input("Phone Number", placeholder="e.g. +91 98765 43210")
                
                # Department & Role
                col_dept, col_role = st.columns(2)
                with col_dept:
                    department = st.selectbox("Department*", config.DEPARTMENTS)
                with col_role:
                    role = st.selectbox("Role*", config.ROLES)
                    
                # Password Inputs
                col_p1, col_p2 = st.columns(2)
                with col_p1:
                    password = st.text_input("Password*", type="password", placeholder="••••••••")
                with col_p2:
                    confirm_password = st.text_input("Confirm Password*", type="password", placeholder="••••••••")
                
                st.markdown("<small style='color: #94a3b8;'>* Required fields. Password must be 8+ chars with uppercase, lowercase, numbers, and special characters.</small>", unsafe_allow_html=True)
                
                register_submitted = st.form_submit_button("Register Account")
                
                if register_submitted:
                    # Basic field validation
                    if not first_name or not last_name or not username or not email or not password:
                        st.error("⚠️ Please fill in all required fields marked with *.")
                    elif not utils.is_valid_email(email):
                        st.error("⚠️ Invalid email format. Please use a valid email address.")
                    elif password != confirm_password:
                        st.error("⚠️ Passwords do not match.")
                    else:
                        # Password strength check
                        is_strong, pwd_msg = utils.validate_password_strength(password)
                        if not is_strong:
                            st.error(f"⚠️ {pwd_msg}")
                        else:
                            with next(get_db()) as db:
                                success, msg = AuthService.register_user(
                                    db=db,
                                    username=username.strip(),
                                    email=email.strip(),
                                    first_name=first_name.strip(),
                                    last_name=last_name.strip(),
                                    phone=phone.strip(),
                                    department=department,
                                    role=role,
                                    password=password
                                )
                                if success:
                                    st.success("🎉 Account created successfully! Please proceed to the Sign In tab.")
                                else:
                                    st.error(f"❌ {msg}")
            st.markdown('</div>', unsafe_allow_html=True)
