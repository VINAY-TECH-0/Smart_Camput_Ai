import streamlit as st
import pandas as pd
from datetime import datetime
from database import get_db
from models import StudentRecord, Faculty, Attendance, ActivityLog
from components.navbar import render_navbar
from components.cards import render_welcome_card, render_kpi_card, render_quick_action_card
from components.charts import render_pie_chart, render_bar_chart
from services.database_service import DatabaseService
from sqlalchemy import func

def show_dashboard():
    # Navbar Header
    render_navbar("Campus Dashboard")
    
    db = next(get_db())
    
    # 1. Fetch Dynamic KPI Data
    try:
        total_students = db.query(StudentRecord).filter(StudentRecord.status == "Active").count()
        total_faculty = db.query(Faculty).filter(Faculty.status == "Active").count()
        
        # Attendance % calculation
        total_att = db.query(Attendance).count()
        present_att = db.query(Attendance).filter(Attendance.status.in_(["Present", "Late"])).count()
        attendance_pct = f"{(present_att / total_att * 100):.1f}%" if total_att > 0 else "0.0%"
        
        # Total departments with active records
        dept_count = db.query(StudentRecord.department).distinct().count()
        if dept_count == 0:
            dept_count = 7  # Config default count
            
    except Exception as e:
        st.error(f"Error fetching dashboard statistics: {e}")
        total_students, total_faculty, attendance_pct, dept_count = 0, 0, "0%", 0
        
    # Welcome banner card
    first_name = st.session_state.get("auth_first_name", "User")
    role = st.session_state.get("auth_role", "Student")
    render_welcome_card(first_name, role)
    
    # 2. KPI cards layout
    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    with kpi_col1:
        render_kpi_card("Total Students", f"{total_students}", "👥", "text-gradient-blue", "Active student profiles")
    with kpi_col2:
        render_kpi_card("Faculty Members", f"{total_faculty}", "🎓", "text-gradient-teal", "Registered professors")
    with kpi_col3:
        render_kpi_card("Attendance Rate", attendance_pct, "📝", "text-gradient-purple", "Term average present")
    with kpi_col4:
        render_kpi_card("Departments", f"{dept_count}", "🏛️", "text-gradient-amber", "Academic subdivisions")
        
    st.markdown("<br/>", unsafe_allow_html=True)
    
    # 3. Main Dashboard Body (Splitting charts & logs)
    body_col1, body_col2 = st.columns([3, 2])
    
    with body_col1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Campus Enrollment Statistics</h3>", unsafe_allow_html=True)
        
        # Load charts
        # Chart 1: Student Distribution across departments
        students_query = db.query(StudentRecord.department, func.count(StudentRecord.id).label("count")).group_by(StudentRecord.department).all()
        if students_query:
            df_stud = pd.DataFrame(students_query, columns=["Department", "Students"])
            render_pie_chart(df_stud, "Department", "Students", "Active Student Share")
        else:
            st.info("No student data available to chart.")
            
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Quick Actions panel
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Quick Operations</h3>", unsafe_allow_html=True)
        
        act_col1, act_col2, act_col3 = st.columns(3)
        with act_col1:
            if st.button("👥 Directory", use_container_width=True):
                st.session_state.current_page = "Students"
                st.rerun()
            render_quick_action_card("Student Directory", "Manage active campus enrollment records, search, filter, and export data.", "📂")
        with act_col2:
            if st.button("📝 Attendance", use_container_width=True):
                st.session_state.current_page = "Attendance"
                st.rerun()
            render_quick_action_card("Mark Attendance", "Register today's class ledger logs or export CSV summaries.", "✍️")
        with act_col3:
            if st.button("🤖 Assistant", use_container_width=True):
                st.session_state.current_page = "AI Assistant"
                st.rerun()
            render_quick_action_card("Ask AI Counselor", "Incorporate LLMs for timetables, summaries, and Q&A support.", "🧠")
            
        st.markdown('</div>', unsafe_allow_html=True)
        
    with body_col2:
        # Recent activity logs feed
        st.markdown('<div class="glass-card" style="height: 100%;">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Recent Campus Activity</h3>", unsafe_allow_html=True)
        
        recent_logs = DatabaseService.get_recent_activity(db, limit=8)
        
        if recent_logs:
            for log in recent_logs:
                time_str = log.timestamp.strftime("%H:%M") if log.timestamp else ""
                date_str = log.timestamp.strftime("%b %d") if log.timestamp else ""
                
                # Check log category for indicator
                indicator_color = "#3b82f6"
                if "Delete" in log.action or "Remove" in log.action:
                    indicator_color = "#ef4444"
                elif "Add" in log.action or "Register" in log.action:
                    indicator_color = "#10b981"
                elif "Login" in log.action:
                    indicator_color = "#a855f7"
                
                log_item_html = f"""
                <div style="display: flex; align-items: flex-start; gap: 12px; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.03);">
                    <div style="width: 8px; height: 8px; border-radius: 50%; background: {indicator_color}; margin-top: 6px; flex-shrink: 0;"></div>
                    <div style="flex-grow: 1;">
                        <div style="display: flex; justify-content: space-between; align-items: baseline;">
                            <strong style="font-size: 0.9rem; color: #f8fafc;">{log.action}</strong>
                            <span style="font-size: 0.75rem; color: #64748b;">{date_str} • {time_str}</span>
                        </div>
                        <p style="margin: 2px 0 0 0; color: #94a3b8; font-size: 0.85rem;">{log.details or ''}</p>
                    </div>
                </div>
                """
                st.markdown(log_item_html, unsafe_allow_html=True)
        else:
            st.info("No system activity logs found.")
            
        st.markdown('</div>', unsafe_allow_html=True)
        
    db.close()
