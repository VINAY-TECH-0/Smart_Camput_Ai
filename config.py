import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# MySQL Database Configurations
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "smart_campus_ai")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "password")

# AI Settings
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# Secret key for security operations
SECRET_KEY = os.getenv("SECRET_KEY", "dev_smart_campus_key_2026")

# Build the connection string for MySQL
MYSQL_DB_URL = f"mysql+mysqlconnector://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"

# SQLite local fallback database URL
SQLITE_DB_URL = "sqlite:///smart_campus.db"

# Page titles & UI Settings
APP_NAME = "Smart Campus AI"
DEPARTMENTS = [
    "Computer Science & Engineering",
    "Electronics & Communication",
    "Information Technology",
    "Mechanical Engineering",
    "Electrical Engineering",
    "Civil Engineering",
    "Data Science & AI"
]

DESIGNATIONS = [
    "Dean / Director",
    "Professor",
    "Associate Professor",
    "Assistant Professor",
    "Lecturer",
    "Visiting Faculty",
    "Teaching Assistant"
]

ROLES = ["Admin", "Faculty", "Student"]
