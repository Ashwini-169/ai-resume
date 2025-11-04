"""
Fresh FastAPI Application with OOP Design
Fixed all lifespan and shutdown issues
"""
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
import os
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
class Config:
    """Application configuration"""
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-this-in-production")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
    UPLOAD_DIR = Path("uploads")
    
    @classmethod
    def init_directories(cls):
        """Initialize required directories"""
        cls.UPLOAD_DIR.mkdir(exist_ok=True)
        logger.info(f"✅ Upload directory ready: {cls.UPLOAD_DIR}")


# Pydantic models
class UserRegister(BaseModel):
    """User registration model"""
    name: str
    email: str
    password: str


class UserLogin(BaseModel):
    """User login model"""
    email: str
    password: str


class Token(BaseModel):
    """Token response model"""
    access_token: str
    token_type: str


class UserResponse(BaseModel):
    """User response model"""
    id: int
    name: str
    email: str


# Services
class AuthService:
    """Authentication service with OOP design"""
    
    def __init__(self):
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.users_db = {}  # In-memory user store for testing
        self.user_counter = 1
        logger.info("✅ AuthService initialized")
    
    def hash_password(self, password: str) -> str:
        """Hash a password"""
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def create_access_token(self, data: Dict[str, Any]) -> str:
        """Create JWT access token"""
        try:
            to_encode = data.copy()
            expire = datetime.utcnow() + timedelta(minutes=Config.ACCESS_TOKEN_EXPIRE_MINUTES)
            to_encode.update({"exp": expire})
            return jwt.encode(to_encode, Config.SECRET_KEY, algorithm=Config.ALGORITHM)
        except Exception as e:
            logger.error(f"JWT encoding error: {e}")
            # Fallback to simple token
            import secrets
            return f"token_{secrets.token_urlsafe(32)}"
    
    def register_user(self, user_data: UserRegister) -> Dict[str, Any]:
        """Register a new user"""
        # Check if user exists
        if user_data.email in self.users_db:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Create user
        user_id = self.user_counter
        self.user_counter += 1
        
        hashed_password = self.hash_password(user_data.password)
        
        user = {
            "id": user_id,
            "name": user_data.name,
            "email": user_data.email,
            "password": hashed_password,
            "created_at": datetime.utcnow()
        }
        
        self.users_db[user_data.email] = user
        logger.info(f"✅ User registered: {user_data.email}")
        
        # Create token
        access_token = self.create_access_token({"sub": user_data.email, "user_id": user_id})
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user_id,
                "name": user_data.name,
                "email": user_data.email
            }
        }
    
    def login_user(self, login_data: UserLogin) -> Dict[str, Any]:
        """Authenticate user and return token"""
        user = self.users_db.get(login_data.email)
        
        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        if not self.verify_password(login_data.password, user["password"]):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        logger.info(f"✅ User logged in: {login_data.email}")
        
        # Create token
        access_token = self.create_access_token({"sub": user["email"], "user_id": user["id"]})
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"]
            }
        }
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        for user in self.users_db.values():
            if user["id"] == user_id:
                return user
        return None


class ResumeService:
    """Resume upload and processing service"""
    
    def __init__(self):
        self.resumes_db = {}  # In-memory resume store
        self.resume_counter = 1
        logger.info("✅ ResumeService initialized")
    
    def save_resume(self, file: UploadFile, user_id: int) -> Dict[str, Any]:
        """Save uploaded resume"""
        try:
            # Generate filename
            resume_id = self.resume_counter
            self.resume_counter += 1
            
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"resume_{user_id}_{timestamp}_{file.filename}"
            filepath = Config.UPLOAD_DIR / filename
            
            # Save file
            with open(filepath, "wb") as f:
                content = file.file.read()
                f.write(content)
            
            # Store metadata
            resume_data = {
                "id": resume_id,
                "user_id": user_id,
                "filename": filename,
                "original_filename": file.filename,
                "filepath": str(filepath),
                "file_size": len(content),
                "content_type": file.content_type,
                "uploaded_at": datetime.utcnow(),
                "version": 1
            }
            
            self.resumes_db[resume_id] = resume_data
            
            logger.info(f"✅ Resume saved: {filename} (ID: {resume_id}, User: {user_id})")
            
            return {
                "resume_id": resume_id,
                "user_id": user_id,
                "filename": file.filename,
                "file_size": len(content),
                "version": 1,
                "uploaded_at": resume_data["uploaded_at"].isoformat(),
                "message": "Resume uploaded successfully"
            }
            
        except Exception as e:
            logger.error(f"❌ Resume upload failed: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to upload resume: {str(e)}")
    
    def get_user_resumes(self, user_id: int):
        """Get all resumes for a user"""
        return [r for r in self.resumes_db.values() if r["user_id"] == user_id]


# Initialize FastAPI app
app = FastAPI(
    title="Dynamic AI Resume Builder API",
    description="AI-powered resume tailoring and skill gap analysis service",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
auth_service = AuthService()
resume_service = ResumeService()

# Initialize on startup
Config.init_directories()


# API Endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Dynamic AI Resume Builder API v2.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "auth": "operational",
            "resume": "operational"
        }
    }


@app.post("/api/auth/register", response_model=Dict[str, Any])
async def register(user: UserRegister):
    """Register a new user"""
    logger.info(f"📝 Registration request: {user.email}")
    return auth_service.register_user(user)


@app.post("/api/auth/login", response_model=Dict[str, Any])
async def login(credentials: UserLogin):
    """Login user"""
    logger.info(f"🔐 Login request: {credentials.email}")
    return auth_service.login_user(credentials)


@app.post("/api/resume/upload")
async def upload_resume(
    file: UploadFile = File(...),
    user_id: int = Form(...)
):
    """Upload resume file"""
    logger.info(f"📄 Resume upload request: User {user_id}, File: {file.filename}")
    
    # Validate file type
    if not file.filename.endswith(('.pdf', '.doc', '.docx')):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only PDF, DOC, and DOCX files are allowed"
        )
    
    # Validate user exists
    user = auth_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    return resume_service.save_resume(file, user_id)


@app.get("/api/resume/user/{user_id}")
async def get_user_resumes(user_id: int):
    """Get all resumes for a user"""
    user = auth_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    resumes = resume_service.get_user_resumes(user_id)
    return {
        "user_id": user_id,
        "resume_count": len(resumes),
        "resumes": resumes
    }


if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting Dynamic AI Resume Builder API v2.0...")
    uvicorn.run(app, host="127.0.0.1", port=8080)
