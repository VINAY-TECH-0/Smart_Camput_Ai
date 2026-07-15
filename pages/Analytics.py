import streamlit as st
import pandas as pd
from database import get_db
from models import StudentRecord, Faculty, Attendance
from components.navbar import render_navbar
from components.charts import render_bar_chart, render_pie_chart, render_line_chart, render_area_chart
from sqlalchemy import func
import utils

logger = utils.get_logger("AnalyticsUI")

def show_analytics():
    render_navbar("System Analytics")
    
    db = next(get_db())
    
    # Check if there are records
    students_exists = db.query(StudentRecord).count() > 0
    
    if not students_exists:
        st.info("💡 No database records available yet. Please register students and mark attendance to see analytics charts.")
        db.close()
        return
        
    # --- Top Row: Distribution & Growth ---
    col_g1, col_g2 = st.columns(2)
    
    with col_g1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        # Student count by Department
        stud_dept = db.query(StudentRecord.department, func.count(StudentRecord.id).label("count")).group_by(StudentRecord.department).all()
        df_stud = pd.DataFrame(stud_dept, columns=["Department", "Students"])
        render_pie_chart(df_stud, "Department", "Students", "Student Department Distribution")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_g2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        # Student growth over enrollment years
        growth_query = db.query(StudentRecord.enrollment_year, func.count(StudentRecord.id).label("count")).group_by(StudentRecord.enrollment_year).order_by(StudentRecord.enrollment_year).all()
        if growth_query:
            df_growth = pd.DataFrame(growth_query, columns=["Enrollment Year", "Students Enrolled"])
            # Calculate cumulative sum for growth curve
            df_growth["Cumulative Students"] = df_growth["Students Enrolled"].cumsum()
            # Plot as Area chart
            render_area_chart(df_growth, "Enrollment Year", "Cumulative Students", "Student Enrollment Growth Trend", "#4f46e5")
        else:
            st.info("Growth stats unavailable.")
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Second Row: Faculty Comparison & Ratios ---
    col_r1, col_r2 = st.columns(2)
    
    with col_r1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        # Department Wise student & faculty comparison
        # Fetch counts grouped by department
        stud_dept_map = dict(db.query(StudentRecord.department, func.count(StudentRecord.id)).group_by(StudentRecord.department).all())
        fac_dept_map = dict(db.query(Faculty.department, func.count(Faculty.id)).group_by(Faculty.department).all())
        
        # Combine maps
        combined_data = []
        all_depts = set(list(stud_dept_map.keys()) + list(fac_dept_map.keys()))
        for dept in all_depts:
            combined_data.append({
                "Department": dept,
                "Students": stud_dept_map.get(dept, 0),
                "Faculty": fac_dept_map.get(dept, 0)
            })
            
        df_combined = pd.DataFrame(combined_data)
        if not df_combined.empty:
            # Melt for plotting double bar chart side-by-side
            df_melted = df_combined.melt(id_vars="Department", value_vars=["Students", "Faculty"], var_name="Category", value_name="Strength")
            
            import plotly.express as px
            fig_double = px.bar(df_melted, x="Department", y="Strength", color="Category", barmode="group",
                               color_discrete_map={"Students": "#2563eb", "Faculty": "#10b981"})
            
            # Apply dark theme
            fig_double.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#94a3b8'),
                margin=dict(l=40, r=40, t=60, b=40),
                xaxis=dict(gridcolor='rgba(255,255,255,0.04)', linecolor='rgba(255,255,255,0.08)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.04)', linecolor='rgba(255,255,255,0.08)'),
                title={'text': "Department Strength Comparison", 'x': 0.5, 'font': {'color': '#f8fafc'}}
            )
            st.plotly_chart(fig_double, use_container_width=True, config={'displayModeBar': False})
        else:
            st.info("Strength metrics unavailable.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_r2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        # Faculty-to-Student Ratio
        ratio_data = []
        for dept in all_depts:
            s_count = stud_dept_map.get(dept, 0)
            f_count = fac_dept_map.get(dept, 0)
            # Prevent divide by zero: calculate ratio of students per teacher
            ratio = (s_count / f_count) if f_count > 0 else s_count
            ratio_data.append({
                "Department": dept,
                "Student-to-Teacher Ratio": round(ratio, 1)
            })
            
        df_ratio = pd.DataFrame(ratio_data)
        if not df_ratio.empty:
            render_bar_chart(df_ratio, "Department", "Student-to-Teacher Ratio", "Students Per Faculty Member (Lower is Better)", "#f59e0b")
        else:
            st.info("Ratio metrics unavailable.")
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Third Row: Attendance Trends Timeline ---
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    
    # Average attendance percentage mapped day by day
    att_by_date = db.query(Attendance.date, Attendance.status).all()
    if att_by_date:
        df_att_date = pd.DataFrame(att_by_date, columns=["Date", "Status"])
        # Calculate daily rate: (Present + Late) / Total
        daily_rates = []
        for dt, group in df_att_date.groupby("Date"):
            total_d = len(group)
            present_d = len(group[group["Status"].isin(["Present", "Late"])])
            rate = (present_d / total_d * 100) if total_d > 0 else 0
            daily_rates.append({"Date": dt, "Attendance Rate (%)": round(rate, 1)})
            
        df_daily = pd.DataFrame(daily_rates).sort_values("Date")
        render_line_chart(df_daily, "Date", "Attendance Rate (%)", "Timeline of Campus Attendance Rate (%)", "#14b8a6")
    else:
        st.info("Attendance history trend is empty.")
        
    st.markdown('</div>', unsafe_allow_html=True)
    
    db.close()
