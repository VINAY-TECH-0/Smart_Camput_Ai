import streamlit as st
from database import get_db, get_db_status
from models import User, StudentRecord, Faculty, Attendance, ActivityLog, ChatHistory
from services.auth_service import AuthService
from services.database_service import DatabaseService
from components.navbar import render_navbar
import config
import utils

logger = utils.get_logger("SettingsUI")

def show_settings():
    render_navbar("System Settings")
    
    db = next(get_db())
    user_id = st.session_state.get("auth_user_id")
    
    # Fetch active user details
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        st.error("User not found.")
        db.close()
        return

    # Render settings categories in tabs
    tabs = st.tabs(["👤 Profile", "🔑 Security & Passwords", "⚙️ API Integrations", "🖥️ Database Diagnostics"])
    
    # --- TAB 1: PROFILE MANAGEMENT ---
    with tabs[0]:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Edit Personal Profile</h3>", unsafe_allow_html=True)
        
        with st.form("edit_profile_form"):
            col1, col2 = st.columns(2)
            with col1:
                first_name = st.text_input("First Name", value=user.first_name)
                last_name = st.text_input("Last Name", value=user.last_name)
            with col2:
                phone = st.text_input("Phone Number", value=user.phone or "")
                dept_idx = config.DEPARTMENTS.index(user.department) if user.department in config.DEPARTMENTS else 0
                department = st.selectbox("Department", config.DEPARTMENTS, index=dept_idx)
                
            submit_profile = st.form_submit_button("Update Profile Info")
            
            if submit_profile:
                if not first_name or not last_name:
                    st.error("⚠️ First Name and Last Name are required.")
                else:
                    try:
                        user.first_name = first_name.strip()
                        user.last_name = last_name.strip()
                        user.phone = phone.strip()
                        user.department = department
                        
                        db.commit()
                        
                        # Update session states
                        st.session_state.auth_first_name = user.first_name
                        st.session_state.auth_last_name = user.last_name
                        
                        st.success("🎉 Profile updated successfully!")
                        # Log activity
                        DatabaseService.log_activity(db, user_id, "Update Profile", "Updated profile contact details in settings.")
                        st.rerun()
                    except Exception as e:
                        db.rollback()
                        st.error(f"❌ Error updating profile: {e}")
                        
        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 2: SECURITY & PASSWORDS ---
    with tabs[1]:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Change Password</h3>", unsafe_allow_html=True)
        
        with st.form("change_password_form"):
            current_password = st.text_input("Current Password", type="password", placeholder="••••••••")
            new_password = st.text_input("New Password", type="password", placeholder="••••••••")
            confirm_new_password = st.text_input("Confirm New Password", type="password", placeholder="••••••••")
            
            submit_pwd = st.form_submit_button("Change Password")
            
            if submit_pwd:
                if not current_password or not new_password or not confirm_new_password:
                    st.error("⚠️ All password fields are required.")
                elif new_password != confirm_new_password:
                    st.error("⚠️ New passwords do not match.")
                elif not AuthService.check_password(current_password, user.password_hash):
                    st.error("⚠️ Current password is incorrect.")
                else:
                    is_strong, pwd_msg = utils.validate_password_strength(new_password)
                    if not is_strong:
                        st.error(f"⚠️ {pwd_msg}")
                    else:
                        try:
                            # Hash and update
                            user.password_hash = AuthService.hash_password(new_password)
                            db.commit()
                            
                            st.success("🎉 Password updated successfully!")
                            DatabaseService.log_activity(db, user_id, "Change Password", "Updated security account password in settings.")
                            st.rerun()
                        except Exception as e:
                            db.rollback()
                            st.error(f"❌ Error changing password: {e}")
                            
        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 3: API INTEGRATIONS ---
    with tabs[2]:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Configure AI API Keys</h3>", unsafe_allow_html=True)
        st.markdown(
            """
            <p style="color: #94a3b8; font-size: 0.9rem; margin-bottom: 20px;">
                You can configure your own Google (Gemini) or OpenAI API credentials below. Keys entered here are stored 
                in your active browser session state and will override default environment variables. They are not stored 
                in the database.
            </p>
            """, 
            unsafe_allow_html=True
        )
        
        # Pull current key values (session overrides or config defaults)
        curr_gkey = st.session_state.get("override_google_api_key", "")
        curr_okey = st.session_state.get("override_openai_api_key", "")
        
        with st.form("api_keys_form"):
            gkey_input = st.text_input(
                "Google Gemini API Key (GOOGLE_API_KEY)",
                type="password",
                value=curr_gkey,
                placeholder="AIzaSy..."
            )
            okey_input = st.text_input(
                "OpenAI API Key (OPENAI_API_KEY)",
                type="password",
                value=curr_okey,
                placeholder="sk-proj-..."
            )
            
            submit_keys = st.form_submit_button("Save Session Keys")
            
            if submit_keys:
                st.session_state.override_google_api_key = gkey_input.strip()
                st.session_state.override_openai_api_key = okey_input.strip()
                
                st.success("🎉 API keys saved to session memory! LLM calls will now use these credentials.")
                DatabaseService.log_activity(db, user_id, "Save API Keys", "Overrode AI API keys in session state.")
                st.rerun()
                
        # Key Clear button
        if st.button("🗑️ Clear Key Overrides"):
            st.session_state.override_google_api_key = ""
            st.session_state.override_openai_api_key = ""
            st.success("Cleared. Now using environment variables from .env.")
            st.rerun()
            
        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 4: DATABASE DIAGNOSTICS ---
    with tabs[3]:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Database Health Check</h3>", unsafe_allow_html=True)
        
        db_info = get_db_status()
        
        # Dynamic row counts
        try:
            row_counts = {
                "users": db.query(User).count(),
                "student_records": db.query(StudentRecord).count(),
                "faculty": db.query(Faculty).count(),
                "attendance": db.query(Attendance).count(),
                "activity_logs": db.query(ActivityLog).count(),
                "chat_history": db.query(ChatHistory).count()
            }
        except Exception as e:
            row_counts = {}
            logger.error(f"Row count diagnostics error: {e}")
            
        # Draw status grid
        status_color = "#10b981" if db_info["connected"] else "#ef4444"
        status_text = "HEALTHY" if db_info["connected"] else "OFFLINE"
        
        st.markdown(
            f"""
            <div style="background: rgba(15, 23, 42, 0.4); border: 1px solid rgba(255,255,255,0.05); border-radius: 8px; padding: 16px; margin-bottom: 20px;">
                <div style="font-size: 1.1rem; font-weight: 600; display: flex; align-items: center; gap: 8px;">
                    <span style="width: 10px; height: 10px; border-radius:50%; background: {status_color};"></span>
                    Connection Status: <span style="color: {status_color};">{status_text}</span>
                </div>
                <div style="font-size: 0.9rem; color: #94a3b8; margin-top: 10px; line-height: 1.6;">
                    <strong>Active Engine Type:</strong> {db_info['type']}<br/>
                    <strong>Host:</strong> {db_info['host']}<br/>
                    <strong>Database File/Schema Name:</strong> {db_info['database']}
                </div>
            </div>
            """, 
            unsafe_allow_html=True
        )
        
        if row_counts:
            st.markdown("<h4 style='color:#f8fafc;'>Table Statistics</h4>", unsafe_allow_html=True)
            
            # Format row count as a list of boxes
            cols_stats = st.columns(3)
            idx_c = 0
            for tbl, cnt in row_counts.items():
                with cols_stats[idx_c % 3]:
                    st.markdown(
                        f"""
                        <div style="background: rgba(30, 41, 59, 0.4); border: 1px solid rgba(255,255,255,0.04); border-radius: 8px; padding: 12px; margin-bottom: 12px; text-align: center;">
                            <div style="font-size: 0.8rem; text-transform: uppercase; color: #94a3b8;">{tbl}</div>
                            <div style="font-size: 1.8rem; font-weight: 800; color: #14b8a6; margin-top: 4px;">{cnt}</div>
                        </div>
                        """, 
                        unsafe_allow_html=True
                    )
                idx_c += 1
                
        st.markdown('</div>', unsafe_allow_html=True)
        
    db.close()
ZOOM_FACTOR = "100%"
