import streamlit as st
import pandas as pd
from datetime import date, datetime
from database import get_db
from services.database_service import DatabaseService
from components.navbar import render_navbar
from components.charts import render_pie_chart, render_bar_chart
import config
import utils

logger = utils.get_logger("AttendanceUI")

def show_attendance():
    render_navbar("Attendance Ledger")
    
    db = next(get_db())
    
    # Render two tabs: "Mark Attendance" and "Reports & History"
    tabs = st.tabs(["📝 Mark Attendance", "📊 Reports & History"])
    
    # --- TAB 1: MARK ATTENDANCE ---
    with tabs[0]:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Select Class & Date</h3>", unsafe_allow_html=True)
        
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            att_dept = st.selectbox("Department", config.DEPARTMENTS, key="att_mark_dept")
        with col_c2:
            att_date = st.date_input("Date", value=date.today(), max_value=date.today(), key="att_mark_date")
            
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Get sheet for chosen dept and date
        sheet = DatabaseService.get_attendance_sheet(db, att_dept, att_date)
        
        if not sheet:
            st.info(f"💡 No active student records found for {att_dept}. Please add students in this department first.")
        else:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown(f"<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Registry Sheet: {att_dept} ({att_date.strftime('%b %d, %Y')})</h3>", unsafe_allow_html=True)
            
            # Form to submit attendance
            with st.form("mark_attendance_form"):
                # Header row
                cols_header = st.columns([2, 3, 3])
                with cols_header[0]: st.markdown("**Roll Number**")
                with cols_header[1]: st.markdown("**Student Name**")
                with cols_header[2]: st.markdown("**Status**")
                st.markdown("<hr style='margin: 8px 0; border-color: rgba(255,255,255,0.08);'/>", unsafe_allow_html=True)
                
                # List students
                updated_statuses = []
                for idx, student in enumerate(sheet):
                    cols_row = st.columns([2, 3, 3])
                    with cols_row[0]:
                        st.markdown(f"**`{student['roll_number']}`**")
                    with cols_row[1]:
                        st.markdown(student['name'])
                    with cols_row[2]:
                        # Radio button in horizontal format
                        status_options = ["Present", "Absent", "Late"]
                        default_idx = status_options.index(student['status'])
                        status_sel = st.radio(
                            label=f"Status for {student['roll_number']}",
                            options=status_options,
                            index=default_idx,
                            horizontal=True,
                            label_visibility="collapsed",
                            key=f"att_choice_{student['student_id']}_{idx}"
                        )
                        updated_statuses.append({
                            "student_id": student['student_id'],
                            "status": status_sel
                        })
                    st.markdown("<hr style='margin: 4px 0; border-color: rgba(255,255,255,0.03);'/>", unsafe_allow_html=True)
                
                # Submit button
                submit_btn = st.form_submit_button("✅ Submit Attendance Registry")
                
                if submit_btn:
                    username_marked = st.session_state.get("auth_username", "Faculty")
                    success, msg = DatabaseService.save_attendance(
                        db=db,
                        department=att_dept,
                        date_val=att_date,
                        attendance_data=updated_statuses,
                        marked_by=username_marked
                    )
                    if success:
                        st.success(f"🎉 {msg}")
                        # Log activity
                        DatabaseService.log_activity(
                            db, 
                            st.session_state.auth_user_id, 
                            "Mark Attendance", 
                            f"Marked attendance ledger for {att_dept} on {att_date}"
                        )
                        st.rerun()
                    else:
                        st.error(f"❌ {msg}")
                        
            st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 2: REPORTS & HISTORY ---
    with tabs[1]:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Generate Attendance Report</h3>", unsafe_allow_html=True)
        
        col_r1, col_r2, col_r3 = st.columns(3)
        with col_r1:
            report_dept = st.selectbox("Department", ["All"] + config.DEPARTMENTS, key="att_report_dept")
        with col_r2:
            start_dt = st.date_input("Start Date", value=date(2026, 7, 1), key="att_report_start")
        with col_r3:
            end_dt = st.date_input("End Date", value=date.today(), key="att_report_end")
            
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Query attendance summary DataFrame
        df_att = DatabaseService.get_attendance_summary_df(db, report_dept, start_dt, end_dt)
        
        if df_att.empty:
            st.info("No attendance records found matching the filters.")
        else:
            rep_col1, rep_col2 = st.columns([1, 1])
            
            with rep_col1:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                # Present vs Absent ratio
                df_counts = df_att['Status'].value_counts().reset_index()
                df_counts.columns = ['Status', 'Count']
                render_pie_chart(df_counts, "Status", "Count", "Overall Status Breakdown")
                st.markdown('</div>', unsafe_allow_html=True)
                
            with rep_col2:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                # Trend by Date
                # Group by Date and Status to plot a stacked bar or simple status counts
                df_trend = df_att.groupby(['Date', 'Status']).size().unstack(fill_value=0).reset_index()
                # Ensure all categories exist in trend columns
                for col in ["Present", "Absent", "Late"]:
                    if col not in df_trend.columns:
                        df_trend[col] = 0
                
                # Plot daily counts using a bar chart
                df_trend_melted = df_trend.melt(id_vars='Date', value_vars=['Present', 'Absent', 'Late'], var_name='Status', value_name='Count')
                fig_trend = px.bar(df_trend_melted, x='Date', y='Count', color='Status', barmode='group',
                                  color_discrete_map={'Present': '#10b981', 'Absent': '#ef4444', 'Late': '#fbbf24'})
                fig_trend.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#94a3b8'),
                    margin=dict(l=40, r=40, t=60, b=40),
                    xaxis=dict(gridcolor='rgba(255,255,255,0.04)', linecolor='rgba(255,255,255,0.08)'),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.04)', linecolor='rgba(255,255,255,0.08)'),
                    title={'text': "Daily Attendance Trends", 'x': 0.5, 'font': {'color': '#f8fafc'}}
                )
                st.plotly_chart(fig_trend, use_container_width=True, config={'displayModeBar': False})
                st.markdown('</div>', unsafe_allow_html=True)
                
            # History log table
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Detailed Records</h3>", unsafe_allow_html=True)
            st.dataframe(df_att, use_container_width=True)
            
            # Export CSV
            utils.download_csv(df_att, f"attendance_report_{datetime.now().strftime('%Y%m%d')}.csv", "📥 Download Attendance CSV")
            st.markdown('</div>', unsafe_allow_html=True)
            
    db.close()
