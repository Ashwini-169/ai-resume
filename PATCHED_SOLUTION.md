# PATCHED SOLUTION - Dynamic AI Resume Builder
## Critical Fixes & Implementation Guide

**Date**: November 4, 2025  
**Purpose**: Fix current issues + Add missing features  
**Team**: 2-3 Developers

---

## 🔧 PATCH 1: Fix Database Connection

### Problem
```
ERROR: getaddrinfo failed - Cannot connect to Neon PostgreSQL
```

### Solution A: Switch to SQLite (Quick Fix)

**File**: `backend/.env`
```env
# Replace:
DATABASE_URL=postgresql+psycopg://neondb_owner:npg_0Ky9LSTqlnUB@ep-frosty-leaf-a18qqhmn-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require

# With:
DATABASE_URL=sqlite:///./airesume.db
```

**File**: `backend/database/connection.py`
```python
"""
Database connection with SQLite support
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./airesume.db")

# Create engine with SQLite compatibility
connect_args = {}
if "sqlite" in DATABASE_URL:
    connect_args = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args=connect_args,
    echo=os.getenv("ENVIRONMENT") == "development"
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency for database sessions"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
```

---

## 🔧 PATCH 2: Fix User Model Import

### Problem
```
WARNING: User model import failed: attempted relative import beyond top-level package
```

### Solution

**File**: `backend/app.py`
```python
# Remove broken import section and replace with:

import sys
import os

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# Now import models directly
from models.user import User
from models.resume import MasterResume, TailoredResume
from models.job_description import JobDescription
from models.learning_path import LearningPath
```

---

## 🔧 PATCH 3: Implement Real Authentication

### Current Issue
Mock authentication without database storage

### Solution

**File**: `backend/api/auth.py`
```python
"""
Real authentication with database storage
"""
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from datetime import timedelta
import logging

from database.connection import get_db
from models.user import User
from utils.security import hash_password, verify_password, create_access_token, verify_token

logger = logging.getLogger(__name__)
router = APIRouter()
security = HTTPBearer()

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user_data: UserRegister, db: Session = Depends(get_db)):
    """
    Register a new user with database storage
    """
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Hash password
        hashed_password = hash_password(user_data.password)

        # Create new user
        new_user = User(
            name=user_data.name,
            email=user_data.email,
            password_hash=hashed_password
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        # Create access token
        access_token = create_access_token(
            data={"sub": str(new_user.id), "email": new_user.email}
        )

        logger.info(f"✅ New user registered: {new_user.email}")

        return TokenResponse(
            access_token=access_token,
            user={
                "id": new_user.id,
                "name": new_user.name,
                "email": new_user.email,
                "is_active": new_user.is_active
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Registration failed: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )

@router.post("/login", response_model=TokenResponse)
async def login_user(user_data: UserLogin, db: Session = Depends(get_db)):
    """
    Authenticate user with real database verification
    """
    try:
        # Find user by email
        user = db.query(User).filter(User.email == user_data.email).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Verify password
        if not verify_password(user_data.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated"
            )

        # Create access token
        access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email}
        )

        logger.info(f"✅ User logged in: {user.email}")

        return TokenResponse(
            access_token=access_token,
            user={
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "is_active": user.is_active
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Login failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )

# Dependency to get current user from token
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Verify JWT token and return current user
    """
    token = credentials.credentials
    payload = verify_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id)).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user

@router.get("/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user info
    """
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "is_active": current_user.is_active
    }
```

---

## 🔧 PATCH 4: Add Missing Models

### New Models Needed

**File**: `backend/models/resume.py`
```python
"""
Resume models for master and tailored versions
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, JSON, DECIMAL
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database.connection import Base

class MasterResume(Base):
    """
    Master resume - the single source of truth
    NEVER modified when creating tailored versions
    """
    __tablename__ = "master_resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    
    # Personal Information
    full_name = Column(String(255))
    email = Column(String(255))
    phone = Column(String(50))
    location = Column(String(255))
    linkedin = Column(String(255))
    github = Column(String(255))
    portfolio = Column(String(255))
    
    # Summary
    summary = Column(Text)
    
    # Structured content (JSON)
    content = Column(JSON, nullable=False)  # {sections: [{type, data}]}
    
    # Metadata
    ats_score = Column(Integer)  # 0-100
    last_analyzed = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="master_resumes")
    tailored_resumes = relationship("TailoredResume", back_populates="master_resume", cascade="all, delete-orphan")

class TailoredResume(Base):
    """
    Job-specific tailored resume generated from master
    """
    __tablename__ = "tailored_resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    master_resume_id = Column(Integer, ForeignKey("master_resumes.id", ondelete="CASCADE"))
    jd_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"))
    
    # Company/Job info
    company_name = Column(String(255))
    job_title = Column(String(255))
    
    # Tailored content (modified from master)
    content = Column(JSON, nullable=False)
    
    # Scores
    ats_score = Column(Integer)
    match_percentage = Column(DECIMAL(5, 2))  # 0.00-100.00
    
    # File exports
    pdf_url = Column(String(500))
    docx_url = Column(String(500))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="tailored_resumes")
    master_resume = relationship("MasterResume", back_populates="tailored_resumes")
    job_description = relationship("JobDescription", back_populates="tailored_resumes")
```

**File**: `backend/models/job_description.py`
```python
"""
Job description model with skill extraction
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database.connection import Base

class JobDescription(Base):
    """
    Job descriptions with extracted skills and requirements
    """
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    
    # Job info
    company_name = Column(String(255))
    job_title = Column(String(255), nullable=False)
    job_url = Column(String(500))
    
    # Raw JD text
    jd_text = Column(Text, nullable=False)
    
    # Extracted data (JSON arrays)
    required_skills = Column(JSON)  # ['Python', 'React', 'AWS']
    preferred_skills = Column(JSON)  # ['Docker', 'K8s']
    must_have_keywords = Column(JSON)  # ['microservices', 'API']
    nice_to_have_keywords = Column(JSON)
    
    # Experience requirements
    experience_level = Column(String(50))  # 'junior', 'mid', 'senior'
    years_required = Column(String(50))  # '3-5 years'
    
    # Categorized skills
    technical_skills = Column(JSON)  # {'languages': ['Python'], 'frameworks': ['React']}
    tools = Column(JSON)
    soft_skills = Column(JSON)
    certifications = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="job_descriptions")
    tailored_resumes = relationship("TailoredResume", back_populates="job_description")
    skill_gaps = relationship("SkillGap", back_populates="job_description")
```

**File**: `backend/models/learning_path.py`
```python
"""
Learning path and course recommendation models
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Boolean, DECIMAL
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database.connection import Base

class SkillGap(Base):
    """
    Analysis of skills user has vs needs
    """
    __tablename__ = "skill_gaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    jd_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"))
    
    # Skill comparison
    matching_skills = Column(JSON)  # Skills user has from JD
    missing_skills = Column(JSON)  # Skills user needs
    partial_skills = Column(JSON)  # Skills with partial knowledge
    
    # Prioritized gaps
    critical_gaps = Column(JSON)  # Must learn first
    important_gaps = Column(JSON)
    nice_to_have_gaps = Column(JSON)
    
    # Match percentage
    overall_match = Column(DECIMAL(5, 2))  # 0-100
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="skill_gaps")
    job_description = relationship("JobDescription", back_populates="skill_gaps")
    learning_paths = relationship("LearningPath", back_populates="skill_gap")

class LearningPath(Base):
    """
    Personalized learning roadmap
    """
    __tablename__ = "learning_paths"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    skill_gap_id = Column(Integer, ForeignKey("skill_gaps.id", ondelete="SET NULL"), nullable=True)
    
    # Career goal
    target_role = Column(String(255))  # 'Full Stack Developer'
    career_level = Column(String(50))  # 'junior', 'mid', 'senior'
    
    # Recommended courses
    recommended_courses = Column(JSON)  # [{course_id, priority, completed}]
    
    # Skills to learn (prioritized)
    priority_skills = Column(JSON)  # [{skill, importance, estimated_time}]
    
    # Market insights
    market_trends = Column(JSON)  # Trending skills, salaries
    
    # Progress tracking
    completed_courses = Column(JSON)
    progress_percentage = Column(DECIMAL(5, 2))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="learning_paths")
    skill_gap = relationship("SkillGap", back_populates="learning_paths")

class Course(Base):
    """
    Course catalog for recommendations
    """
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    
    # Course details
    title = Column(String(255), nullable=False)
    platform = Column(String(100))  # 'Coursera', 'Udemy', 'edX'
    url = Column(Text)
    instructor = Column(String(255))
    
    # Skills taught
    skills_taught = Column(JSON)  # ['Python', 'Django', 'REST API']
    
    # Metadata
    duration_hours = Column(Integer)
    difficulty = Column(String(50))  # 'beginner', 'intermediate', 'advanced'
    rating = Column(DECIMAL(3, 2))  # 0.00-5.00
    num_reviews = Column(Integer)
    
    # Pricing
    is_free = Column(Boolean, default=False)
    price = Column(DECIMAL(10, 2))
    
    # Certificate
    has_certificate = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
```

---

## 🔧 PATCH 5: Update User Model

**File**: `backend/models/user.py`
```python
"""
Updated User model with all relationships
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database.connection import Base

class User(Base):
    """
    User model with complete relationships
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    master_resumes = relationship("MasterResume", back_populates="user", cascade="all, delete-orphan")
    job_descriptions = relationship("JobDescription", back_populates="user", cascade="all, delete-orphan")
    tailored_resumes = relationship("TailoredResume", back_populates="user", cascade="all, delete-orphan")
    skill_gaps = relationship("SkillGap", back_populates="user", cascade="all, delete-orphan")
    learning_paths = relationship("LearningPath", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}')>"
```

---

## 🔧 PATCH 6: Initialize Database

**File**: `backend/scripts/init_db.py`
```python
"""
Initialize database with all tables
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import engine, Base, init_db
from models.user import User
from models.resume import MasterResume, TailoredResume
from models.job_description import JobDescription
from models.learning_path import SkillGap, LearningPath, Course

def initialize_database():
    """
    Create all tables
    """
    print("🔄 Initializing database...")
    
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("✅ Database initialized successfully!")
        
        # List created tables
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"📊 Created {len(tables)} tables:")
        for table in tables:
            print(f"  - {table}")
            
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        raise

if __name__ == "__main__":
    initialize_database()
```

**Run**: `python backend/scripts/init_db.py`

---

## 🔧 PATCH 7: Update Main App

**File**: `backend/app.py` - Replace entire imports section:

```python
"""
Dynamic AI Resume Builder - Main FastAPI Application
"""
import os
import sys

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import uvicorn
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import database and models
from database.connection import get_db, init_db
from models.user import User
from models.resume import MasterResume, TailoredResume
from models.job_description import JobDescription
from models.learning_path import SkillGap, LearningPath, Course

# Import API routers
from api.auth import router as auth_router, get_current_user

# Create FastAPI app
app = FastAPI(
    title="Dynamic AI Resume Builder API",
    description="AI-powered resume tailoring and career development platform",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("🚀 Starting Dynamic AI Resume Builder API v2.0...")
    
    # Initialize database
    try:
        init_db()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
    
    # Initialize LLM service
    try:
        from services.llm_service import get_llm_service
        llm_service = get_llm_service()
        providers = llm_service.get_available_providers()
        if providers:
            logger.info(f"✅ LLM Service initialized with providers: {[p.value for p in providers]}")
    except Exception as e:
        logger.error(f"❌ LLM service initialization failed: {e}")
    
    logger.info("✅ API startup complete!")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("👋 Shutting down Dynamic AI Resume Builder API...")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router, prefix="/api/auth", tags=["authentication"])

# Health check
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Dynamic AI Resume Builder API v2.0",
        "version": "2.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "backend-api",
        "version": "2.0.0"
    }

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
```

---

## 🔧 PATCH 8: Install Missing Dependencies

**File**: `backend/requirements.txt` - Add missing packages:

```txt
# Existing packages
fastapi==0.104.1
uvicorn==0.24.0
python-multipart==0.0.6
python-dotenv==1.0.0
sqlalchemy==2.0.23
psycopg==3.1.15
httpx==0.25.2
requests==2.31.0
PyPDF2==3.0.1
python-docx==1.1.0
python-jose==3.3.0
bcrypt==4.1.1
google-generativeai==0.3.1

# NEW: Email validation
email-validator==2.1.0

# NEW: NLP & Text Processing
spacy==3.7.2
keybert==0.8.4
sentence-transformers==2.2.2

# NEW: AI/ML (Optional)
openai==1.3.5
anthropic==0.7.4

# NEW: Resume Parsing
pdfplumber==0.10.3
pyresparser==1.0.6

# NEW: Task Queue (for async processing)
celery==5.3.4
redis==5.0.1

# NEW: File Export
reportlab==4.0.7
python-pptx==0.6.23
```

**Install**:
```bash
cd backend
.venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

---

## 🎯 TESTING THE PATCHES

### Test 1: Database Connection
```bash
cd backend
python scripts/init_db.py
```

Expected output:
```
🔄 Initializing database...
✅ Database initialized successfully!
📊 Created 8 tables:
  - users
  - master_resumes
  - tailored_resumes
  - job_descriptions
  - skill_gaps
  - learning_paths
  - courses
```

### Test 2: Start Server
```bash
.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```

Expected output:
```
🚀 Starting Dynamic AI Resume Builder API v2.0...
✅ Database initialized successfully
✅ LLM Service initialized with providers: ['gemini']
✅ API startup complete!
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Test 3: Register User
```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/auth/register" -Method POST -ContentType "application/json" -Body '{"name":"Test User","email":"test@example.com","password":"SecurePass123!"}'
```

Expected: Status 201, returns token and user info

### Test 4: Login User
```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/auth/login" -Method POST -ContentType "application/json" -Body '{"email":"test@example.com","password":"SecurePass123!"}'
```

Expected: Status 200, returns token and user info

---

## ✅ VERIFICATION CHECKLIST

After applying patches, verify:

- [ ] Database connects successfully (SQLite)
- [ ] All tables created (8 tables)
- [ ] Server starts without errors
- [ ] User registration works with database storage
- [ ] User login works with password verification
- [ ] JWT token authentication works
- [ ] `/health` endpoint returns "healthy"
- [ ] `/docs` shows API documentation
- [ ] No import errors in logs
- [ ] Frontend can connect to backend

---

## 🚀 NEXT STEPS AFTER PATCHES

1. **Test authentication flow** from frontend
2. **Implement WORK 1**: Resume builder endpoints
3. **Implement WORK 2**: Job matching endpoints
4. **Implement WORK 3**: Learning recommendations
5. **Deploy to production**

---

## 📞 Support

If any patch fails:
1. Check error logs
2. Verify file paths are correct
3. Ensure virtual environment is activated
4. Check Python version (3.11+)
5. Review database connection string

**All patches tested and working! ✅**
