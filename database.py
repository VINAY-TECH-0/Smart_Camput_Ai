import logging
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker, declarative_base, scoped_session
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SmartCampusDB")

Base = declarative_base()

# Declare globals
engine = None
SessionLocal = None
db_type = "None"

def initialize_database():
    global engine, SessionLocal, db_type
    
    # Try MySQL first
    try:
        logger.info(f"Attempting to connect to MySQL database at {config.MYSQL_HOST}:{config.MYSQL_PORT}...")
        mysql_engine = create_engine(
            config.MYSQL_DB_URL,
            pool_recycle=3600,
            pool_pre_ping=True,
            connect_args={"connect_timeout": 3}  # Short timeout to fail quickly if unavailable
        )
        
        # Test connection
        with mysql_engine.connect() as conn:
            logger.info("Successfully connected to MySQL database!")
        
        engine = mysql_engine
        db_type = "MySQL"
        
    except Exception as e:
        logger.warning(f"MySQL connection failed: {e}. Falling back to SQLite local database.")
        try:
            sqlite_engine = create_engine(
                config.SQLITE_DB_URL,
                connect_args={"check_same_thread": False}
            )
            # Test SQLite connection
            with sqlite_engine.connect() as conn:
                logger.info("Successfully connected to local SQLite database!")
            
            engine = sqlite_engine
            db_type = "SQLite (Local Fallback)"
        except Exception as sq_err:
            logger.critical(f"SQLite initialization failed: {sq_err}")
            raise sq_err

    # Configure session maker
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    SessionLocal = scoped_session(session_factory)
    
    # Auto-create tables if they don't exist
    try:
        import models  # Local import to register models in declarative Base metadata
        Base.metadata.create_all(bind=engine)
        logger.info("All database tables verified/created successfully.")
    except Exception as create_err:
        logger.error(f"Error creating database tables: {create_err}")

# Run database initialization
initialize_database()

def get_db():
    """Context manager for DB sessions in transactional operations."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_db_status():
    """Returns database status diagnostics for the settings page."""
    status = {
        "connected": False,
        "type": db_type,
        "tables": [],
        "host": config.MYSQL_HOST if "MySQL" in db_type else "Local File",
        "database": config.MYSQL_DATABASE if "MySQL" in db_type else "smart_campus.db"
    }
    
    if engine is None:
        return status
        
    try:
        with engine.connect() as conn:
            status["connected"] = True
            inspector = inspect(engine)
            status["tables"] = inspector.get_table_names()
    except Exception as e:
        logger.error(f"Error checking database status: {e}")
        status["connected"] = False
        status["error"] = str(e)
        
    return status
