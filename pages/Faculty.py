import streamlit as st
import pandas as pd
from datetime import datetime, date
from database import get_db
from services.database_service import DatabaseService
from components.navbar import render_navbar
import config
import utils

logger = utils.get_logger("FacultyUI")

def show_faculty():
    render_navbar("Faculty Registry")
    
    db = next(get_db())
    
    # Initialize session states
    if "fac_page" not in st.session_state:
        st.session_state.fac_page = 1
    if "edit_faculty_id" not in st.session_state:
        st.session_state.edit_faculty_id = None
    if "show_fac_add_form" not in st.session_state:
        st.session_state.show_fac_add_form = False
        
    # --- Action Forms (Add / Edit) ---
    
    # 1. ADD FACULTY FORM
    if st.session_state.show_fac_add_form:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Add New Faculty</h3>", unsafe_allow_html=True)
        
        with st.form("add_faculty_form"):
            col1, col2 = st.columns(2)
            with col1:
                employee_id = st.text_input("Employee ID*", placeholder="e.g. FAC-CSE-012")
                first_name = st.text_input("First Name*", placeholder="Robert")
                last_name = st.text_input("Last Name*", placeholder="Johnson")
                email = st.text_input("Email Address*", placeholder="r.johnson@faculty.edu")
            with col2:
                phone = st.text_input("Phone Number", placeholder="e.g. +91 98765 11111")
                department = st.selectbox("Department*", config.DEPARTMENTS)
                designation = st.selectbox("Designation*", config.DESIGNATIONS)
                joining_date = st.date_input("Joining Date*", value=date.today())
                status = st.selectbox("Status", ["Active", "Inactive"])
                
            submitted = st.form_submit_button("Save Faculty Record")
            
            if submitted:
                if not employee_id or not first_name or not last_name or not email or not joining_date:
                    st.error("⚠️ Please fill in all required fields marked with *.")
                elif not utils.is_valid_email(email):
                    st.error("⚠️ Invalid email format.")
                else:
                    faculty_data = {
                        "employee_id": employee_id.strip().upper(),
                        "first_name": first_name.strip(),
                        "last_name": last_name.strip(),
                        "email": email.strip(),
                        "phone": phone.strip(),
                        "department": department,
                        "designation": designation,
                        "joining_date": joining_date,
                        "status": status
                    }
                    success, msg = DatabaseService.add_faculty(db, faculty_data, st.session_state.auth_user_id)
                    if success:
                        st.success(f"🎉 {msg}")
                        st.session_state.show_fac_add_form = False
                        st.rerun()
                    else:
                        st.error(f"❌ {msg}")
                        
        if st.button("Cancel Add", key="cancel_fac_add"):
            st.session_state.show_fac_add_form = False
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # 2. EDIT FACULTY FORM
    if st.session_state.edit_faculty_id:
        from models import Faculty as FacModel
        fac_to_edit = db.query(FacModel).filter(FacModel.id == st.session_state.edit_faculty_id).first()
        
        if fac_to_edit:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown(f"<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Edit Faculty: {fac_to_edit.employee_id}</h3>", unsafe_allow_html=True)
            
            with st.form("edit_faculty_form"):
                col1, col2 = st.columns(2)
                with col1:
                    employee_id = st.text_input("Employee ID*", value=fac_to_edit.employee_id)
                    first_name = st.text_input("First Name*", value=fac_to_edit.first_name)
                    last_name = st.text_input("Last Name*", value=fac_to_edit.last_name)
                    email = st.text_input("Email Address*", value=fac_to_edit.email)
                with col2:
                    phone = st.text_input("Phone Number", value=fac_to_edit.phone or "")
                    dept_idx = config.DEPARTMENTS.index(fac_to_edit.department) if fac_to_edit.department in config.DEPARTMENTS else 0
                    department = st.selectbox("Department*", config.DEPARTMENTS, index=dept_idx)
                    des_idx = config.DESIGNATIONS.index(fac_to_edit.designation) if fac_to_edit.designation in config.DESIGNATIONS else 0
                    designation = st.selectbox("Designation*", config.DESIGNATIONS, index=des_idx)
                    joining_date = st.date_input("Joining Date*", value=fac_to_edit.joining_date if fac_to_edit.joining_date else date.today())
                    status_idx = ["Active", "Inactive"].index(fac_to_edit.status) if fac_to_edit.status in ["Active", "Inactive"] else 0
                    status = st.selectbox("Status", ["Active", "Inactive"], index=status_idx)
                    
                submitted = st.form_submit_button("Update Faculty Record")
                
                if submitted:
                    if not employee_id or not first_name or not last_name or not email or not joining_date:
                        st.error("⚠️ Please fill in all required fields.")
                    elif not utils.is_valid_email(email):
                        st.error("⚠️ Invalid email format.")
                    else:
                        faculty_data = {
                            "employee_id": employee_id.strip().upper(),
                            "first_name": first_name.strip(),
                            "last_name": last_name.strip(),
                            "email": email.strip(),
                            "phone": phone.strip(),
                            "department": department,
                            "designation": designation,
                            "joining_date": joining_date,
                            "status": status
                        }
                        success, msg = DatabaseService.update_faculty(db, fac_to_edit.id, faculty_data, st.session_state.auth_user_id)
                        if success:
                            st.success(f"🎉 {msg}")
                            st.session_state.edit_faculty_id = None
                            st.rerun()
                        else:
                            st.error(f"❌ {msg}")
                            
            if st.button("Cancel Edit", key="cancel_fac_edit"):
                st.session_state.edit_faculty_id = None
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    # --- Search & Filters ---
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Faculty Directory</h3>", unsafe_allow_html=True)
    
    col_s1, col_s2, col_s3, col_s4 = st.columns([2, 1, 1, 1])
    with col_s1:
        search_query = st.text_input("Search Faculty", placeholder="Search by name, employee ID, or email...", label_visibility="collapsed", key="fac_search_inp")
    with col_s2:
        department_filter = st.selectbox("Filter Department", ["All"] + config.DEPARTMENTS, label_visibility="collapsed", key="fac_dept_filter")
    with col_s3:
        status_filter = st.selectbox("Filter Status", ["All", "Active", "Inactive"], label_visibility="collapsed", key="fac_status_filter")
    with col_s4:
        if not st.session_state.show_fac_add_form:
            if st.button("➕ Add Faculty", use_container_width=True, key="add_fac_trigger_btn"):
                st.session_state.show_fac_add_form = True
                st.rerun()
                
    st.markdown('</div>', unsafe_allow_html=True)

    # --- Faculty Grid ---
    page_size = 8
    faculty_list, total_records = DatabaseService.get_faculty(
        db,
        search_query=search_query.strip(),
        department=department_filter,
        status=status_filter,
        page=st.session_state.fac_page,
        page_size=page_size
    )
    
    if faculty_list:
        # Render a header row
        header_cols = st.columns([1.5, 2, 2.5, 2, 1, 1.5])
        with header_cols[0]: st.markdown("**Employee ID**")
        with header_cols[1]: st.markdown("**Full Name**")
        with header_cols[2]: st.markdown("**Designation & Dept**")
        with header_cols[3]: st.markdown("**Contact Details**")
        with header_cols[4]: st.markdown("**Status**")
        with header_cols[5]: st.markdown("**Actions**")
        st.markdown("<hr style='margin: 8px 0; border-color: rgba(255,255,255,0.08);'/>", unsafe_allow_html=True)
        
        for fac in faculty_list:
            cols = st.columns([1.5, 2, 2.5, 2, 1, 1.5])
            
            # Employee ID
            with cols[0]:
                st.markdown(f"**`{fac.employee_id}`**")
            
            # Full Name
            with cols[1]:
                st.markdown(f"{fac.first_name} {fac.last_name}")
                
            # Designation & Dept
            with cols[2]:
                st.markdown(f"**{fac.designation}**<br/><span style='font-size: 0.8rem; color:#cbd5e1;'>{fac.department}</span>", unsafe_allow_html=True)
                
            # Contact Info
            with cols[3]:
                st.markdown(f"<span style='font-size: 0.8rem; color:#94a3b8;'>✉️ {fac.email}<br/>📞 {fac.phone or 'N/A'}</span>", unsafe_allow_html=True)
                
            # Status Badge
            with cols[4]:
                badge_bg = "rgba(16, 185, 129, 0.15)" if fac.status == "Active" else "rgba(239, 68, 68, 0.15)"
                badge_fg = "#10b981" if fac.status == "Active" else "#ef4444"
                st.markdown(f'<span style="background: {badge_bg}; color: {badge_fg}; border: 1px solid {badge_fg}40; padding: 2px 8px; border-radius: 12px; font-size: 0.75rem; font-weight: 600;">{fac.status}</span>', unsafe_allow_html=True)
                
            # Inline actions
            with cols[5]:
                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    if st.button("✏️", key=f"fac_edit_{fac.id}", help="Edit faculty"):
                        st.session_state.edit_faculty_id = fac.id
                        st.rerun()
                with col_btn2:
                    if st.button("🗑️", key=f"fac_del_{fac.id}", help="Delete faculty"):
                        success, msg = DatabaseService.delete_faculty(db, fac.id, st.session_state.auth_user_id)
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
            if st.button("◀ Previous", disabled=(st.session_state.fac_page <= 1), key="fac_prev_btn"):
                st.session_state.fac_page -= 1
                st.rerun()
        with col_pag2:
            st.markdown(f"<div style='text-align: center; color: #94a3b8; padding-top: 8px;'>Page {st.session_state.fac_page} of {total_pages} ({total_records} records)</div>", unsafe_allow_html=True)
        with col_pag3:
            if st.button("Next ▶", disabled=(st.session_state.fac_page >= total_pages), key="fac_next_btn"):
                st.session_state.fac_page += 1
                st.rerun()
                
        # CSV Exporting
        st.markdown("---")
        df_export = DatabaseService.get_faculty_df(db, department_filter)
        if not df_export.empty:
            utils.download_csv(df_export, f"faculty_report_{department_filter.lower().replace(' ', '_')}.csv", "📥 Export Faculty CSV")
            
    else:
        st.info("No faculty records found matching the filters.")
        
    db.close()
