import logging
from datetime import datetime, date
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from models import StudentRecord, Faculty, Attendance, ActivityLog, User, ChatHistory
import config

logger = logging.getLogger("DatabaseService")

class DatabaseService:
    # --- Student Records CRUD ---
    @staticmethod
    def get_students(
        db: Session,
        search_query: str = "",
        department: str = "All",
        status: str = "All",
        page: int = 1,
        page_size: int = 10
    ) -> tuple[list[StudentRecord], int]:
        """Fetch filtered students with pagination."""
        query = db.query(StudentRecord)
        
        if search_query:
            q_filter = f"%{search_query}%"
            query = query.filter(
                or_(
                    StudentRecord.first_name.like(q_filter),
                    StudentRecord.last_name.like(q_filter),
                    StudentRecord.roll_number.like(q_filter),
                    StudentRecord.email.like(q_filter)
                )
            )
        
        if department and department != "All":
            query = query.filter(StudentRecord.department == department)
            
        if status and status != "All":
            query = query.filter(StudentRecord.status == status)
            
        total_count = query.count()
        
        # Paginate
        offset = (page - 1) * page_size
        students = query.order_by(StudentRecord.roll_number).offset(offset).limit(page_size).all()
        
        return students, total_count

    @staticmethod
    def add_student(db: Session, student_data: dict, current_user_id: int = None) -> tuple[bool, str]:
        """Insert a new student record."""
        try:
            # Check unique constraints
            exists_roll = db.query(StudentRecord).filter(StudentRecord.roll_number == student_data['roll_number']).first()
            if exists_roll:
                return False, f"Roll Number '{student_data['roll_number']}' already exists."
                
            exists_email = db.query(StudentRecord).filter(StudentRecord.email == student_data['email']).first()
            if exists_email:
                return False, f"Email '{student_data['email']}' is already associated with another student."

            new_student = StudentRecord(**student_data)
            db.add(new_student)
            db.commit()

            # Log activity
            DatabaseService.log_activity(
                db, 
                current_user_id, 
                "Add Student", 
                f"Added student: {new_student.first_name} {new_student.last_name} ({new_student.roll_number})"
            )
            return True, "Student added successfully."
        except Exception as e:
            db.rollback()
            logger.error(f"Error adding student: {e}")
            return False, f"Database error: {str(e)}"

    @staticmethod
    def update_student(db: Session, student_id: int, student_data: dict, current_user_id: int = None) -> tuple[bool, str]:
        """Update an existing student record."""
        try:
            student = db.query(StudentRecord).filter(StudentRecord.id == student_id).first()
            if not student:
                return False, "Student record not found."

            # Check unique fields on others
            if student.roll_number != student_data['roll_number']:
                exists_roll = db.query(StudentRecord).filter(StudentRecord.roll_number == student_data['roll_number']).first()
                if exists_roll:
                    return False, f"Roll Number '{student_data['roll_number']}' already exists."

            if student.email != student_data['email']:
                exists_email = db.query(StudentRecord).filter(StudentRecord.email == student_data['email']).first()
                if exists_email:
                    return False, f"Email '{student_data['email']}' already exists."

            for key, val in student_data.items():
                setattr(student, key, val)
                
            db.commit()
            
            # Log activity
            DatabaseService.log_activity(
                db, 
                current_user_id, 
                "Update Student", 
                f"Updated student: {student.first_name} {student.last_name} ({student.roll_number})"
            )
            return True, "Student updated successfully."
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating student: {e}")
            return False, f"Database error: {str(e)}"

    @staticmethod
    def delete_student(db: Session, student_id: int, current_user_id: int = None) -> tuple[bool, str]:
        """Delete a student record."""
        try:
            student = db.query(StudentRecord).filter(StudentRecord.id == student_id).first()
            if not student:
                return False, "Student record not found."
                
            roll = student.roll_number
            name = f"{student.first_name} {student.last_name}"
            
            db.delete(student)
            db.commit()
            
            DatabaseService.log_activity(
                db, 
                current_user_id, 
                "Delete Student", 
                f"Deleted student: {name} ({roll})"
            )
            return True, "Student deleted successfully."
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting student: {e}")
            return False, f"Database error: {str(e)}"

    @staticmethod
    def get_students_df(db: Session, department: str = "All") -> pd.DataFrame:
        """Fetch students as a Pandas DataFrame for reports/CSVs."""
        query = db.query(StudentRecord)
        if department and department != "All":
            query = query.filter(StudentRecord.department == department)
        
        students = query.all()
        data = []
        for s in students:
            data.append({
                "Roll Number": s.roll_number,
                "First Name": s.first_name,
                "Last Name": s.last_name,
                "Email": s.email,
                "Phone": s.phone,
                "Department": s.department,
                "Enrollment Year": s.enrollment_year,
                "Status": s.status,
                "Created At": s.created_at.strftime("%Y-%m-%d %H:%M") if s.created_at else ""
            })
        return pd.DataFrame(data)

    # --- Faculty Records CRUD ---
    @staticmethod
    def get_faculty(
        db: Session,
        search_query: str = "",
        department: str = "All",
        status: str = "All",
        page: int = 1,
        page_size: int = 10
    ) -> tuple[list[Faculty], int]:
        """Fetch filtered faculty with pagination."""
        query = db.query(Faculty)
        
        if search_query:
            q_filter = f"%{search_query}%"
            query = query.filter(
                or_(
                    Faculty.first_name.like(q_filter),
                    Faculty.last_name.like(q_filter),
                    Faculty.employee_id.like(q_filter),
                    Faculty.email.like(q_filter)
                )
            )
        
        if department and department != "All":
            query = query.filter(Faculty.department == department)
            
        if status and status != "All":
            query = query.filter(Faculty.status == status)
            
        total_count = query.count()
        offset = (page - 1) * page_size
        faculty = query.order_by(Faculty.employee_id).offset(offset).limit(page_size).all()
        
        return faculty, total_count

    @staticmethod
    def add_faculty(db: Session, faculty_data: dict, current_user_id: int = None) -> tuple[bool, str]:
        """Insert a new faculty record."""
        try:
            exists_emp = db.query(Faculty).filter(Faculty.employee_id == faculty_data['employee_id']).first()
            if exists_emp:
                return False, f"Employee ID '{faculty_data['employee_id']}' already exists."
                
            exists_email = db.query(Faculty).filter(Faculty.email == faculty_data['email']).first()
            if exists_email:
                return False, f"Email '{faculty_data['email']}' already exists."

            new_faculty = Faculty(**faculty_data)
            db.add(new_faculty)
            db.commit()

            DatabaseService.log_activity(
                db, 
                current_user_id, 
                "Add Faculty", 
                f"Added faculty: {new_faculty.first_name} {new_faculty.last_name} ({new_faculty.employee_id})"
            )
            return True, "Faculty added successfully."
        except Exception as e:
            db.rollback()
            logger.error(f"Error adding faculty: {e}")
            return False, f"Database error: {str(e)}"

    @staticmethod
    def update_faculty(db: Session, faculty_id: int, faculty_data: dict, current_user_id: int = None) -> tuple[bool, str]:
        """Update an existing faculty record."""
        try:
            fac = db.query(Faculty).filter(Faculty.id == faculty_id).first()
            if not fac:
                return False, "Faculty record not found."

            if fac.employee_id != faculty_data['employee_id']:
                exists_emp = db.query(Faculty).filter(Faculty.employee_id == faculty_data['employee_id']).first()
                if exists_emp:
                    return False, f"Employee ID '{faculty_data['employee_id']}' already exists."

            if fac.email != faculty_data['email']:
                exists_email = db.query(Faculty).filter(Faculty.email == faculty_data['email']).first()
                if exists_email:
                    return False, f"Email '{faculty_data['email']}' already exists."

            for key, val in faculty_data.items():
                setattr(fac, key, val)
                
            db.commit()
            
            DatabaseService.log_activity(
                db, 
                current_user_id, 
                "Update Faculty", 
                f"Updated faculty: {fac.first_name} {fac.last_name} ({fac.employee_id})"
            )
            return True, "Faculty updated successfully."
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating faculty: {e}")
            return False, f"Database error: {str(e)}"

    @staticmethod
    def delete_faculty(db: Session, faculty_id: int, current_user_id: int = None) -> tuple[bool, str]:
        """Delete a faculty record."""
        try:
            fac = db.query(Faculty).filter(Faculty.id == faculty_id).first()
            if not fac:
                return False, "Faculty record not found."
                
            emp_id = fac.employee_id
            name = f"{fac.first_name} {fac.last_name}"
            
            db.delete(fac)
            db.commit()
            
            DatabaseService.log_activity(
                db, 
                current_user_id, 
                "Delete Faculty", 
                f"Deleted faculty: {name} ({emp_id})"
            )
            return True, "Faculty deleted successfully."
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting faculty: {e}")
            return False, f"Database error: {str(e)}"

    @staticmethod
    def get_faculty_df(db: Session, department: str = "All") -> pd.DataFrame:
        """Fetch faculty as a Pandas DataFrame."""
        query = db.query(Faculty)
        if department and department != "All":
            query = query.filter(Faculty.department == department)
        
        faculty = query.all()
        data = []
        for f in faculty:
            data.append({
                "Employee ID": f.employee_id,
                "First Name": f.first_name,
                "Last Name": f.last_name,
                "Email": f.email,
                "Phone": f.phone,
                "Department": f.department,
                "Designation": f.designation,
                "Joining Date": f.joining_date.strftime("%Y-%m-%d") if f.joining_date else "",
                "Status": f.status
            })
        return pd.DataFrame(data)

    # --- Attendance Records CRUD & Querying ---
    @staticmethod
    def get_attendance_sheet(db: Session, department: str, date_val: date) -> list[dict]:
        """Retrieve attendance registry list for students in a department on a specific date."""
        # Find all students in this department
        students = db.query(StudentRecord).filter(
            StudentRecord.department == department,
            StudentRecord.status == "Active"
        ).order_by(StudentRecord.roll_number).all()

        sheet = []
        for s in students:
            att = db.query(Attendance).filter(
                Attendance.student_id == s.id,
                Attendance.date == date_val
            ).first()
            
            sheet.append({
                "student_id": s.id,
                "roll_number": s.roll_number,
                "name": f"{s.first_name} {s.last_name}",
                "status": att.status if att else "Present", # default option
                "marked": att is not None
            })
        return sheet

    @staticmethod
    def save_attendance(db: Session, department: str, date_val: date, attendance_data: list[dict], marked_by: str) -> tuple[bool, str]:
        """Save/Update bulk attendance registry sheet."""
        try:
            for item in attendance_data:
                student_id = item['student_id']
                status = item['status']
                
                # Check if attendance record exists
                att = db.query(Attendance).filter(
                    Attendance.student_id == student_id,
                    Attendance.date == date_val
                ).first()
                
                if att:
                    att.status = status
                    att.marked_by = marked_by
                else:
                    new_att = Attendance(
                        student_id=student_id,
                        date=date_val,
                        status=status,
                        marked_by=marked_by
                    )
                    db.add(new_att)
            db.commit()
            return True, "Attendance saved successfully."
        except Exception as e:
            db.rollback()
            logger.error(f"Error saving attendance: {e}")
            return False, f"Database error: {str(e)}"

    @staticmethod
    def get_attendance_summary_df(db: Session, department: str = "All", start_date: date = None, end_date: date = None) -> pd.DataFrame:
        """Retrieve attendance summaries for analysis/plotting."""
        query = db.query(Attendance).join(StudentRecord)
        
        if department and department != "All":
            query = query.filter(StudentRecord.department == department)
        if start_date:
            query = query.filter(Attendance.date >= start_date)
        if end_date:
            query = query.filter(Attendance.date <= end_date)
            
        records = query.all()
        data = []
        for r in records:
            data.append({
                "Date": r.date,
                "Roll Number": r.student.roll_number,
                "Name": f"{r.student.first_name} {r.student.last_name}",
                "Department": r.student.department,
                "Status": r.status,
                "Marked By": r.marked_by
            })
        return pd.DataFrame(data)

    # --- Chat History & Logger ---
    @staticmethod
    def log_activity(db: Session, user_id: int | None, action: str, details: str = None):
        """Append a system activity log."""
        try:
            log = ActivityLog(user_id=user_id, action=action, details=details)
            db.add(log)
            db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"Error logging activity '{action}': {e}")

    @staticmethod
    def get_recent_activity(db: Session, limit: int = 10) -> list[ActivityLog]:
        """Fetch chronological activity logs."""
        return db.query(ActivityLog).order_by(ActivityLog.timestamp.desc()).limit(limit).all()

    @staticmethod
    def save_chat_message(db: Session, user_id: int, session_id: str, role: str, message: str):
        """Insert a chat transaction."""
        try:
            chat = ChatHistory(user_id=user_id, session_id=session_id, role=role, message=message)
            db.add(chat)
            db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"Error saving chat message: {e}")

    @staticmethod
    def get_chat_history(db: Session, user_id: int, session_id: str) -> list[ChatHistory]:
        """Fetch chat history messages."""
        return db.query(ChatHistory).filter(
            ChatHistory.user_id == user_id,
            ChatHistory.session_id == session_id
        ).order_by(ChatHistory.timestamp.asc()).all()

    @staticmethod
    def get_chat_sessions(db: Session, user_id: int) -> list[str]:
        """Fetch unique session IDs for a user."""
        sessions = db.query(ChatHistory.session_id).filter(
            ChatHistory.user_id == user_id
        ).distinct().all()
        return [s[0] for s in sessions]

    # --- Dummy Data Seeder ---
    @staticmethod
    def seed_sample_data(db: Session):
        """Pre-populate the database with a default admin and dummy student/faculty logs."""
        # 1. Seed Default Admin User if empty
        try:
            user_count = db.query(User).count()
            if user_count == 0:
                logger.info("Empty User table detected. Seeding default administrator...")
                from services.auth_service import AuthService
                admin_pwd_hash = AuthService.hash_password("Password@123")
                admin_user = User(
                    username="admin",
                    email="admin@campus.edu",
                    first_name="System",
                    last_name="Administrator",
                    phone="9876543210",
                    department="Computer Science & Engineering",
                    role="Admin",
                    password_hash=admin_pwd_hash
                )
                db.add(admin_user)
                db.commit()
                logger.info("Default administrator account created: Username='admin', Password='Password@123'")
        except Exception as u_err:
            db.rollback()
            logger.error(f"Error seeding default admin: {u_err}")

        # 2. Seed Student and Faculty details
        student_count = db.query(StudentRecord).count()
        if student_count > 0:
            return  # already contains students
            
        logger.info("Empty student database detected. Seeding sample students, faculty, and attendance logs...")
        
        # Add sample students
        sample_students = [
            {"roll_number": "CS-2023-001", "first_name": "Aarav", "last_name": "Sharma", "email": "aarav.sharma@campus.edu", "phone": "9876543210", "department": "Computer Science & Engineering", "enrollment_year": 2023, "status": "Active"},
            {"roll_number": "CS-2023-002", "first_name": "Ananya", "last_name": "Patel", "email": "ananya.patel@campus.edu", "phone": "9876543211", "department": "Computer Science & Engineering", "enrollment_year": 2023, "status": "Active"},
            {"roll_number": "EC-2023-010", "first_name": "Rohan", "last_name": "Verma", "email": "rohan.verma@campus.edu", "phone": "9876543212", "department": "Electronics & Communication", "enrollment_year": 2023, "status": "Active"},
            {"roll_number": "DS-2024-001", "first_name": "Ishaan", "last_name": "Gupta", "email": "ishaan.gupta@campus.edu", "phone": "9876543213", "department": "Data Science & AI", "enrollment_year": 2024, "status": "Active"},
            {"roll_number": "DS-2024-002", "first_name": "Meera", "last_name": "Nair", "email": "meera.nair@campus.edu", "phone": "9876543214", "department": "Data Science & AI", "enrollment_year": 2024, "status": "Active"},
            {"roll_number": "ME-2023-005", "first_name": "Kabir", "last_name": "Singh", "email": "kabir.singh@campus.edu", "phone": "9876543215", "department": "Mechanical Engineering", "enrollment_year": 2023, "status": "Active"},
            {"roll_number": "EE-2024-008", "first_name": "Diya", "last_name": "Rao", "email": "diya.rao@campus.edu", "phone": "9876543216", "department": "Electrical Engineering", "enrollment_year": 2024, "status": "Active"},
            {"roll_number": "IT-2023-015", "first_name": "Arjun", "last_name": "Reddy", "email": "arjun.reddy@campus.edu", "phone": "9876543217", "department": "Information Technology", "enrollment_year": 2023, "status": "Active"},
            {"roll_number": "CE-2024-003", "first_name": "Kriti", "last_name": "Sen", "email": "kriti.sen@campus.edu", "phone": "9876543218", "department": "Civil Engineering", "enrollment_year": 2024, "status": "Inactive"}
        ]
        
        for std in sample_students:
            db.add(StudentRecord(**std))
        db.commit()

        # Add sample faculty
        sample_faculty = [
            {"employee_id": "FAC-CSE-001", "first_name": "Dr. Rajesh", "last_name": "Kumar", "email": "rajesh.kumar@faculty.edu", "phone": "9812345670", "department": "Computer Science & Engineering", "designation": "Professor", "joining_date": date(2015, 6, 15), "status": "Active"},
            {"employee_id": "FAC-DSAI-002", "first_name": "Dr. Shalini", "last_name": "Joshi", "email": "shalini.joshi@faculty.edu", "phone": "9812345671", "department": "Data Science & AI", "designation": "Associate Professor", "joining_date": date(2018, 7, 10), "status": "Active"},
            {"employee_id": "FAC-ECE-003", "first_name": "Prof. Amit", "last_name": "Mishra", "email": "amit.mishra@faculty.edu", "phone": "9812345672", "department": "Electronics & Communication", "designation": "Professor", "joining_date": date(2012, 1, 5), "status": "Active"},
            {"employee_id": "FAC-ME-004", "first_name": "Dr. Vikram", "last_name": "Choudhury", "email": "vikram.c@faculty.edu", "phone": "9812345673", "department": "Mechanical Engineering", "designation": "Assistant Professor", "joining_date": date(2021, 8, 20), "status": "Active"}
        ]
        
        for fac in sample_faculty:
            db.add(Faculty(**fac))
        db.commit()

        # Add some sample attendance for the past week
        students_records = db.query(StudentRecord).all()
        dates_to_seed = [date(2026, 7, 7), date(2026, 7, 8), date(2026, 7, 9), date(2026, 7, 10), date(2026, 7, 13), date(2026, 7, 14)]
        
        import random
        for d in dates_to_seed:
            for s in students_records:
                if s.status == "Active":
                    status_choice = random.choices(["Present", "Absent", "Late"], weights=[80, 15, 5])[0]
                    db.add(Attendance(
                        student_id=s.id,
                        date=d,
                        status=status_choice,
                        marked_by="System Initializer"
                    ))
        db.commit()
        
        # Log seeder event
        DatabaseService.log_activity(None, None, "Seed Database", "Pre-populated database tables with initial sample records.")
        logger.info("Database seeding successfully completed!")
