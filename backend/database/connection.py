"""
Database connection and session management for Dynamic AI Resume Builder
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()


# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./airesume.db")
ECHO = os.getenv("ENVIRONMENT", "development") == "development"

# Detect DB type and configure engine
engine_kwargs = {"echo": ECHO, "pool_pre_ping": True, "pool_recycle": 300}
connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
    engine = create_engine(DATABASE_URL, connect_args=connect_args, **engine_kwargs)

elif DATABASE_URL.startswith("postgresql") or DATABASE_URL.startswith("postgres"):
    # Neon PostgreSQL: common issues
    # 1. SSL required: add ?sslmode=require to DATABASE_URL
    # 2. DNS: ensure host resolves, use IP if needed
    # 3. Pooling: Neon recommends disabling persistent connections for serverless
    # Example: postgresql+psycopg://user:pass@host:port/dbname?sslmode=require
    # If you see getaddrinfo errors, check your network/firewall and host spelling
    engine = create_engine(DATABASE_URL, **engine_kwargs)

elif DATABASE_URL.startswith("oracle") or "oracle+oracledb" in DATABASE_URL:
    # Oracle 21c via oracledb driver
    # Example: oracle+oracledb://user:pass@host:port/?service_name=ORCLPDB1
    engine = create_engine(DATABASE_URL, **engine_kwargs)

else:
    # Fallback to SQLite
    connect_args = {"check_same_thread": False}
    engine = create_engine("sqlite:///./airesume.db", connect_args=connect_args, **engine_kwargs)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for models
Base = declarative_base()


def get_db():
    """
    Dependency to get database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_connection():
    """
    Test DB connectivity (Neon, Oracle, SQLite)
    """
    try:
        with engine.connect() as conn:
            result = conn.execute("SELECT 1 FROM DUAL" if engine.dialect.name == "oracle" else "SELECT 1")
            return True
    except Exception as e:
        print(f"DB connection test failed: {e}")
        return False

def init_db():
    """
    Initialize database tables
    """
    Base.metadata.create_all(bind=engine)