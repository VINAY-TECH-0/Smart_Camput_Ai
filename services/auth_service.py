import bcrypt
import logging
from sqlalchemy.orm import Session
from models import User, ActivityLog
import config

logger = logging.getLogger("AuthService")

class AuthService:
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a plain text password using bcrypt."""
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    @staticmethod
    def check_password(password: str, hashed_password: str) -> bool:
        """Verify a password against its bcrypt hash."""
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
        except Exception as e:
            logger.error(f"Error checking password: {e}")
            return False

    @staticmethod
    def register_user(
        db: Session,
        username: str,
        email: str,
        first_name: str,
        last_name: str,
        phone: str,
        department: str,
        role: str,
        password: str
    ) -> tuple[bool, str]:
        """Register a new user in the system."""
        try:
            # Check if username exists
            existing_user = db.query(User).filter(User.username == username).first()
            if existing_user:
                return False, f"Username '{username}' is already registered."

            # Check if email exists
            existing_email = db.query(User).filter(User.email == email).first()
            if existing_email:
                return False, f"Email '{email}' is already registered."

            # Hash the password
            pwd_hash = AuthService.hash_password(password)

            # Create User object
            new_user = User(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                department=department,
                role=role,
                password_hash=pwd_hash
            )

            db.add(new_user)
            db.commit()
            db.refresh(new_user)

            # Log registration activity
            log = ActivityLog(
                user_id=new_user.id,
                action="Registration",
                details=f"User '{username}' registered with role '{role}'."
            )
            db.add(log)
            db.commit()

            return True, "User registered successfully!"

        except Exception as e:
            db.rollback()
            logger.error(f"Registration failed: {e}")
            return False, f"Database registration failed: {str(e)}"

    @staticmethod
    def login_user(db: Session, username_or_email: str, password: str) -> tuple[User | None, str]:
        """Authenticate a user by username or email and password."""
        try:
            # Search by username or email
            user = db.query(User).filter(
                (User.username == username_or_email) | (User.email == username_or_email)
            ).first()

            if not user:
                return None, "Invalid username or email."

            # Verify password
            if not AuthService.check_password(password, user.password_hash):
                return None, "Invalid password."

            # Log login activity
            log = ActivityLog(
                user_id=user.id,
                action="Login",
                details=f"User '{user.username}' successfully logged in."
            )
            db.add(log)
            db.commit()

            return user, "Login successful."

        except Exception as e:
            logger.error(f"Login failed: {e}")
            return None, f"Authentication error: {str(e)}"
