import streamlit as st
import pandas as pd
from database import get_db
from services.database_service import DatabaseService
from components.navbar import render_navbar
import config
import utils

logger = utils.get_logger("StudentsUI")

def show_students():
    render_navbar("Students Management")
    
    db = next(get_db())
    
    # Initialize session states for form management and pagination
    if "std_page" not in st.session_state:
        st.session_state.std_page = 1
    if "edit_student_id" not in st.session_state:
        st.session_state.edit_student_id = None
    if "show_add_form" not in st.session_state:
        st.session_state.show_add_form = False
        
    # --- Action Forms (Add / Edit) ---
    
    # 1. ADD STUDENT FORM
    if st.session_state.show_add_form:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Add New Student</h3>", unsafe_allow_html=True)
        
        with st.form("add_student_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                roll_number = st.text_input("Roll Number*", placeholder="e.g. CS-2023-045")
                first_name = st.text_input("First Name*", placeholder="Alice")
                last_name = st.text_input("Last Name*", placeholder="Smith")
                email = st.text_input("Email Address*", placeholder="alice.smith@campus.edu")
            with col2:
                phone = st.text_input("Phone Number", placeholder="e.g. +91 98765 00000")
                department = st.selectbox("Department*", config.DEPARTMENTS)
                enrollment_year = st.number_input("Enrollment Year*", min_value=2015, max_value=2030, value=2026)
                status = st.selectbox("Status", ["Active", "Inactive"])
                
            submitted = st.form_submit_button("Save Record")
            
            if submitted:
                if not roll_number or not first_name or not last_name or not email:
                    st.error("⚠️ Please fill in all required fields marked with *.")
                elif not utils.is_valid_email(email):
                    st.error("⚠️ Invalid email format.")
                else:
                    student_data = {
                        "roll_number": roll_number.strip().upper(),
                        "first_name": first_name.strip(),
                        "last_name": last_name.strip(),
                        "email": email.strip(),
                        "phone": phone.strip(),
                        "department": department,
                        "enrollment_year": int(enrollment_year),
                        "status": status
                    }
                    success, msg = DatabaseService.add_student(db, student_data, st.session_state.auth_user_id)
                    if success:
                        st.success(f"🎉 {msg}")
                        st.session_state.show_add_form = False
                        st.rerun()
                    else:
                        st.error(f"❌ {msg}")
                        
        if st.button("Cancel", key="cancel_add"):
            st.session_state.show_add_form = False
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # 2. EDIT STUDENT FORM
    if st.session_state.edit_student_id:
        from models import StudentRecord as SR
        student_to_edit = db.query(SR).filter(SR.id == st.session_state.edit_student_id).first()
        
        if student_to_edit:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown(f"<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Edit Student: {student_to_edit.roll_number}</h3>", unsafe_allow_html=True)
            
            with st.form("edit_student_form"):
                col1, col2 = st.columns(2)
                with col1:
                    roll_number = st.text_input("Roll Number*", value=student_to_edit.roll_number)
                    first_name = st.text_input("First Name*", value=student_to_edit.first_name)
                    last_name = st.text_input("Last Name*", value=student_to_edit.last_name)
                    email = st.text_input("Email Address*", value=student_to_edit.email)
                with col2:
                    phone = st.text_input("Phone Number", value=student_to_edit.phone or "")
                    dept_idx = config.DEPARTMENTS.index(student_to_edit.department) if student_to_edit.department in config.DEPARTMENTS else 0
                    department = st.selectbox("Department*", config.DEPARTMENTS, index=dept_idx)
                    enrollment_year = st.number_input("Enrollment Year*", min_value=2015, max_value=2030, value=student_to_edit.enrollment_year)
                    status_idx = ["Active", "Inactive"].index(student_to_edit.status) if student_to_edit.status in ["Active", "Inactive"] else 0
                    status = st.selectbox("Status", ["Active", "Inactive"], index=status_idx)
                    
                submitted = st.form_submit_button("Update Record")
                
                if submitted:
                    if not roll_number or not first_name or not last_name or not email:
                        st.error("⚠️ Please fill in all required fields.")
                    elif not utils.is_valid_email(email):
                        st.error("⚠️ Invalid email format.")
                    else:
                        student_data = {
                            "roll_number": roll_number.strip().upper(),
                            "first_name": first_name.strip(),
                            "last_name": last_name.strip(),
                            "email": email.strip(),
                            "phone": phone.strip(),
                            "department": department,
                            "enrollment_year": int(enrollment_year),
                            "status": status
                        }
                        success, msg = DatabaseService.update_student(db, student_to_edit.id, student_data, st.session_state.auth_user_id)
                        if success:
                            st.success(f"🎉 {msg}")
                            st.session_state.edit_student_id = None
                            st.rerun()
                        else:
                            st.error(f"❌ {msg}")
                            
            if st.button("Cancel Edit"):
                st.session_state.edit_student_id = None
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    # --- Search & Filters ---
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Directory Directory</h3>", unsafe_allow_html=True)
    
    col_s1, col_s2, col_s3, col_s4 = st.columns([2, 1, 1, 1])
    with col_s1:
        search_query = st.text_input("Search Students", placeholder="Search by name, roll number, or email...", label_visibility="collapsed")
    with col_s2:
        department_filter = st.selectbox("Filter Department", ["All"] + config.DEPARTMENTS, label_visibility="collapsed")
    with col_s3:
        status_filter = st.selectbox("Filter Status", ["All", "Active", "Inactive"], label_visibility="collapsed")
    with col_s4:
        if not st.session_state.show_add_form:
            if st.button("➕ Add Student", use_container_width=True):
                st.session_state.show_add_form = True
                st.rerun()
                
    st.markdown('</div>', unsafe_allow_html=True)

    # --- Student Grid ---
    page_size = 8
    students, total_records = DatabaseService.get_students(
        db,
        search_query=search_query.strip(),
        department=department_filter,
        status=status_filter,
        page=st.session_state.std_page,
        page_size=page_size
    )
    
    if students:
        # Render a header row
        header_cols = st.columns([1.5, 2, 2.5, 2, 1, 1.5])
        with header_cols[0]: st.markdown("**Roll Number**")
        with header_cols[1]: st.markdown("**Full Name**")
        with header_cols[2]: st.markdown("**Department**")
        with header_cols[3]: st.markdown("**Contact Info**")
        with header_cols[4]: st.markdown("**Status**")
        with header_cols[5]: st.markdown("**Actions**")
        st.markdown("<hr style='margin: 8px 0; border-color: rgba(255,255,255,0.08);'/>", unsafe_allow_html=True)
        
        for std in students:
            cols = st.columns([1.5, 2, 2.5, 2, 1, 1.5])
            
            # Roll Number
            with cols[0]:
                st.markdown(f"**`{std.roll_number}`**")
            
            # Full Name
            with cols[1]:
                st.markdown(f"{std.first_name} {std.last_name}")
                
            # Department
            with cols[2]:
                st.markdown(f"<span style='font-size: 0.85rem; color:#cbd5e1;'>{std.department}</span>", unsafe_allow_html=True)
                
            # Contact Info
            with cols[3]:
                st.markdown(f"<span style='font-size: 0.8rem; color:#94a3b8;'>✉️ {std.email}<br/>📞 {std.phone or 'N/A'}</span>", unsafe_allow_html=True)
                
            # Status Badge
            with cols[4]:
                badge_bg = "rgba(16, 185, 129, 0.15)" if std.status == "Active" else "rgba(239, 68, 68, 0.15)"
                badge_fg = "#10b981" if std.status == "Active" else "#ef4444"
                st.markdown(f'<span style="background: {badge_bg}; color: {badge_fg}; border: 1px solid {badge_fg}40; padding: 2px 8px; border-radius: 12px; font-size: 0.75rem; font-weight: 600;">{std.status}</span>', unsafe_allow_html=True)
                
            # Inline edit/delete buttons
            with cols[5]:
                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    if st.button("✏️", key=f"edit_{std.id}", help="Edit student"):
                        st.session_state.edit_student_id = std.id
                        st.rerun()
                with col_btn2:
                    if st.button("🗑️", key=f"del_{std.id}", help="Delete student"):
                        # Double check or delete directly
                        success, msg = DatabaseService.delete_student(db, std.id, st.session_state.auth_user_id)
                        if success:
                            st.success("Deleted!")
                            st.rerun()
                        else:
                            st.error(msg)
            st.markdown("<hr style='margin: 8px 0; border-color: rgba(255,255,255,0.03);'/>", unsafe_allow_html=True)
            
        # Pagination & Data Exporter Row
        st.markdown("<br/>", unsafe_allow_html=True)
        col_pag1, col_pag2, col_pag3 = st.columns([1, 2, 1])
        
        # Calculate pagination limits
        total_pages = max(1, (total_records + page_size - 1) // page_size)
        
        with col_pag1:
            if st.button("◀ Previous", disabled=(st.session_state.std_page <= 1)):
                st.session_state.std_page -= 1
                st.rerun()
        with col_pag2:
            st.markdown(f"<div style='text-align: center; color: #94a3b8; padding-top: 8px;'>Page {st.session_state.std_page} of {total_pages} ({total_records} records)</div>", unsafe_allow_html=True)
        with col_pag3:
            if st.button("Next ▶", disabled=(st.session_state.std_page >= total_pages)):
                st.session_state.std_page += 1
                st.rerun()
                
        # CSV Exporting
        st.markdown("---")
        df_export = DatabaseService.get_students_df(db, department_filter)
        if not df_export.empty:
            utils.download_csv(df_export, f"students_report_{department_filter.lower().replace(' ', '_')}.csv", "📥 Export Students CSV")
            
    else:
        st.info("No student records found matching the filters.")
        
    db.close()
