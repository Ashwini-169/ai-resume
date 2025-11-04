"""
Dynamic AI Resume Builder - Merged Backend API
Combines working simple implementation with full database integration
"""
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import secrets
import logging
import bcrypt

# Setup path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("SQLALCHEMY_WARN_20", "0")

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import jwt, JWTError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
class Config:
    """Application configuration"""
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    UPLOAD_DIR = Path("uploads")
    
    @classmethod
    def init_directories(cls):
        """Initialize required directories"""
        cls.UPLOAD_DIR.mkdir(exist_ok=True)
        logger.info(f"✅ Upload directory ready: {cls.UPLOAD_DIR}")

# Initialize directories
Config.init_directories()

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash password with bcrypt, handling length limits"""
    # Truncate password to 72 bytes if needed (bcrypt limit)
    password_bytes = password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
    return bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    password_bytes = plain_password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
    return bcrypt.checkpw(password_bytes, hashed_password.encode('utf-8'))

# Import database components
try:
    from database.connection import get_db, engine, Base
    from models.user import User
    from models.resume import MasterResume, TailoredResume
    from models.job_description import JobDescription
    logger.info("✅ Database models imported successfully")
    DB_AVAILABLE = True
except Exception as e:
    logger.warning(f"⚠️ Database import failed: {e}")
    logger.warning("  Running without database...")
    DB_AVAILABLE = False
    get_db = None
    User = None
    MasterResume = None

# Initialize database and services BEFORE app creation
if DB_AVAILABLE:
    try:
        from services.database_service import DatabaseService
        db_service = DatabaseService()
        
        if db_service.ensure_initialized():
            logger.info("✅ Database initialized successfully")
            info = db_service.get_table_info()
            if "table_count" in info:
                logger.info(f"📊 Found {info['table_count']} database tables")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")

# Initialize LLM service (optional)
try:
    from services.llm_service import get_llm_service
    llm_service = get_llm_service()
    providers = llm_service.get_available_providers()
    if providers:
        logger.info(f"✅ LLM Service initialized: {[p.value for p in providers]}")
except Exception as e:
    logger.warning(f"⚠️ LLM service not available: {e}")

# Initialize FastAPI
app = FastAPI(
    title="Dynamic AI Resume Builder API",
    description="AI-powered resume tailoring and skill gap analysis service",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

logger.info("✅ API startup complete!")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Pydantic models
class UserRegister(BaseModel):
    name: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

# JWT functions
def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    try:
        to_encode = data.copy()
        expire = datetime.utcnow() + (expires_delta or timedelta(minutes=Config.ACCESS_TOKEN_EXPIRE_MINUTES))
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, Config.SECRET_KEY, algorithm=Config.ALGORITHM)
    except Exception as e:
        logger.error(f"JWT encoding error: {e}")
        return f"token_{secrets.token_urlsafe(32)}"

# Root endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Dynamic AI Resume Builder API v2.0",
        "version": "2.0.0",
        "status": "running",
        "docs": "/docs",
        "database": "connected" if DB_AVAILABLE else "unavailable"
    }

@app.get("/health")
async def health_check():
    """Health check with system status"""
    status_info = {
        "status": "healthy",
        "service": "backend-api",
        "version": "2.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "database": "unavailable"
    }
    
    if DB_AVAILABLE:
        try:
            from services.database_service import DatabaseService
            db_service = DatabaseService()
            status_info["database"] = "connected" if db_service.test_connection() else "disconnected"
        except:
            status_info["database"] = "error"
    
    try:
        from services.llm_service import get_llm_service
        llm_service = get_llm_service()
        providers = llm_service.get_available_providers()
        status_info["llm_providers"] = [p.value for p in providers] if providers else []
    except:
        status_info["llm_providers"] = []
    
    return status_info

# Authentication endpoints with database integration
@app.post("/api/auth/register", response_model=TokenResponse)
async def register_user(user_data: UserRegister, db: Session = Depends(get_db) if DB_AVAILABLE else None):
    """
    Register a new user
    
    Example curl command:
    ```bash
    curl -X POST "http://127.0.0.1:8080/api/auth/register" \
      -H "Content-Type: application/json" \
      -d '{"name":"John Doe","email":"john@example.com","password":"password123"}'
    ```
    """
    logger.info(f"📝 Registration request: {user_data.email}")
    
    if not DB_AVAILABLE or db is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service unavailable"
        )
    
    try:
        # Check if user exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create new user
        hashed_password = hash_password(user_data.password)
        new_user = User(
            name=user_data.name,
            email=user_data.email,
            password_hash=hashed_password,
            is_active=True
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        # Create access token
        access_token = create_access_token(
            data={"sub": str(new_user.id), "email": new_user.email}
        )
        
        logger.info(f"✅ User registered: ID={new_user.id}, Email={user_data.email}")
        
        return TokenResponse(
            access_token=access_token,
            user={
                "id": new_user.id,
                "name": new_user.name,
                "email": new_user.email,
                "is_active": new_user.is_active,
                "created_at": new_user.created_at.isoformat() if new_user.created_at else None
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Registration failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )

@app.post("/api/auth/login", response_model=TokenResponse)
async def login_user(credentials: UserLogin, db: Session = Depends(get_db) if DB_AVAILABLE else None):
    """
    Authenticate user and return token
    
    Example curl command:
    ```bash
    curl -X POST "http://127.0.0.1:8080/api/auth/login" \
      -H "Content-Type: application/json" \
      -d '{"email":"ashwini.test@example.com","password":"password123"}'
    ```
    """
    logger.info(f"🔐 Login attempt: {credentials.email}")
    
    if not DB_AVAILABLE or db is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service unavailable"
        )
    
    try:
        # Find user
        user = db.query(User).filter(User.email == credentials.email).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Verify password
        if not verify_password(credentials.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        # Create access token
        access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email}
        )
        
        logger.info(f"✅ User logged in: {credentials.email}")
        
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
            detail=f"Login failed: {str(e)}"
        )

# Resume upload endpoint with database integration
@app.post("/api/resume/upload")
async def upload_resume(
    file: UploadFile = File(...),
    user_id: int = Form(...),
    db: Session = Depends(get_db) if DB_AVAILABLE else None
):
    """
    Upload and parse resume
    
    Example curl command:
    ```bash
    curl -X POST "http://127.0.0.1:8080/api/resume/upload" \
      -F "file=@C:/Users/YourName/Downloads/resume.pdf" \
      -F "user_id=1"
    ```
    """
    logger.info(f"📄 Resume upload: User={user_id}, File={file.filename}")
    
    if not DB_AVAILABLE or db is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service unavailable"
        )
    
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {user_id} not found"
            )
        
        # Validate file type
        if not file.filename.lower().endswith(('.pdf', '.doc', '.docx')):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Only PDF, DOC, and DOCX files are allowed"
            )
        
        # Save file
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"resume_{user_id}_{timestamp}_{file.filename}"
        filepath = Config.UPLOAD_DIR / filename
        
        content = file.file.read()
        with open(filepath, "wb") as f:
            f.write(content)
        
        # Parse resume (basic metadata for now)
        resume_data = {
            "filename": file.filename,
            "file_size": len(content),
            "content_type": file.content_type,
            "uploaded_at": datetime.utcnow().isoformat()
        }
        
        # Create master resume record
        master_resume = MasterResume(
            user_id=user_id,
            resume_data=resume_data,
            pdf_path=str(filepath),
            version=1
        )
        
        db.add(master_resume)
        db.commit()
        db.refresh(master_resume)
        
        logger.info(f"✅ Resume saved: ID={master_resume.id}, File={filename}")
        
        return {
            "resume_id": master_resume.id,
            "user_id": user_id,
            "filename": file.filename,
            "file_size": len(content),
            "version": master_resume.version,
            "uploaded_at": master_resume.created_at.isoformat() if master_resume.created_at else None,
            "message": "Resume uploaded successfully!"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Resume upload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload resume: {str(e)}"
        )

@app.get("/api/resume/user/{user_id}")
async def get_user_resumes(user_id: int, db: Session = Depends(get_db) if DB_AVAILABLE else None):
    """Get all resumes for a user"""
    if not DB_AVAILABLE or db is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service unavailable"
        )
    
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {user_id} not found"
            )
        
        # Get all resumes
        resumes = db.query(MasterResume).filter(MasterResume.user_id == user_id).all()
        
        return {
            "user_id": user_id,
            "count": len(resumes),
            "resumes": [
                {
                    "id": r.id,
                    "version": r.version,
                    "pdf_path": r.pdf_path,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                    "resume_data": r.resume_data
                }
                for r in resumes
            ]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get resumes: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve resumes: {str(e)}"
        )

# Add these routes after your existing endpoints

@app.get("/api/users", tags=["users"])
def get_all_users(db: Session = Depends(get_db)):
    """Get all users (for development/testing only)"""
    users = db.query(User).all()
    return {
        "total": len(users),
        "users": [
            {
                "id": u.id,
                "name": u.name,
                "email": u.email,
                "is_active": u.is_active,
                "created_at": u.created_at.isoformat()
            }
            for u in users
        ]
    }

@app.get("/api/resumes", tags=["resumes"])
def get_all_resumes(db: Session = Depends(get_db)):
    """Get all resumes (for development/testing only)"""
    resumes = db.query(MasterResume).all()
    return {
        "total": len(resumes),
        "resumes": [
            {
                "id": r.id,
                "user_id": r.user_id,
                "filename": r.filename,
                "file_size": r.file_size,
                "version": r.version,
                "uploaded_at": r.uploaded_at.isoformat()
            }
            for r in resumes
        ]
    }

@app.get("/api/user/{user_id}/resumes", tags=["resumes"])
def get_user_resumes(user_id: int, db: Session = Depends(get_db)):
    """Get all resumes for a specific user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    resumes = db.query(MasterResume).filter(MasterResume.user_id == user_id).all()
    return {
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        },
        "total_resumes": len(resumes),
        "resumes": [
            {
                "id": r.id,
                "filename": r.filename,
                "file_size": r.file_size,
                "version": r.version,
                "uploaded_at": r.uploaded_at.isoformat()
            }
            for r in resumes
        ]
    }

# Include existing API routers
try:
    from api.resume_parser import router as resume_parser_router
    app.include_router(resume_parser_router, prefix="/api/resume-parser", tags=["resume-parser"])
    logger.info("✅ Resume parser router included")
except Exception as e:
    logger.warning(f"⚠️ Resume parser router not available: {e}")

try:
    from api.jd_analyzer import router as jd_analyzer_router
    app.include_router(jd_analyzer_router, prefix="/api/jd", tags=["job-description"])
    logger.info("✅ JD analyzer router included")
except Exception as e:
    logger.warning(f"⚠️ JD analyzer router not available: {e}")

try:
    from api.gap_analyzer import router as gap_analyzer_router
    app.include_router(gap_analyzer_router, prefix="/api/gap", tags=["skill-gap"])
    logger.info("✅ Gap analyzer router included")
except Exception as e:
    logger.warning(f"⚠️ Gap analyzer router not available: {e}")

try:
    from api.resume_tailor import router as resume_tailor_router
    app.include_router(resume_tailor_router, prefix="/api/tailor", tags=["resume-tailoring"])
    logger.info("✅ Resume tailor router included")
except Exception as e:
    logger.warning(f"⚠️ Resume tailor router not available: {e}")

try:
    from api.ats_scorer import router as ats_scorer_router
    app.include_router(ats_scorer_router, prefix="/api/ats", tags=["ats-scoring"])
    logger.info("✅ ATS scorer router included")
except Exception as e:
    logger.warning(f"⚠️ ATS scorer router not available: {e}")

# Serve uploaded files
try:
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
except Exception:
    pass

logger.info("✅ Dynamic AI Resume Builder API v2.0 initialized!")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)
