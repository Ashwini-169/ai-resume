"""
Ultra-Simple FastAPI Application - No Auth Complexity
Just for testing endpoints
"""
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any
from datetime import datetime
from pathlib import Path
import secrets
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Initialize FastAPI
app = FastAPI(title="AI Resume Builder API", version="3.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
users_db = {}
resumes_db = {}
user_id_counter = 1
resume_id_counter = 1

# Models
class UserRegister(BaseModel):
    name: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

# Endpoints
@app.get("/")
def root():
    return {"message": "AI Resume Builder API v3.0", "status": "running"}

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "users": len(users_db),
        "resumes": len(resumes_db)
    }

@app.post("/api/auth/register")
def register(user: UserRegister):
    global user_id_counter
    
    logger.info(f"📝 Registration: {user.email}")
    
    # Check existing
    if user.email in users_db:
        raise HTTPException(400, "Email already registered")
    
    # Create user
    user_id = user_id_counter
    user_id_counter += 1
    
    user_data = {
        "id": user_id,
        "name": user.name,
        "email": user.email,
        "password": user.password,  # In real app, hash this!
        "created_at": datetime.utcnow().isoformat()
    }
    
    users_db[user.email] = user_data
    
    # Generate token
    token = f"token_{secrets.token_urlsafe(32)}"
    
    logger.info(f"✅ User registered: ID={user_id}, Email={user.email}")
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "name": user.name,
            "email": user.email
        }
    }

@app.post("/api/auth/login")
def login(credentials: UserLogin):
    logger.info(f"🔐 Login attempt: {credentials.email}")
    
    user = users_db.get(credentials.email)
    if not user or user["password"] != credentials.password:
        raise HTTPException(401, "Invalid credentials")
    
    token = f"token_{secrets.token_urlsafe(32)}"
    
    logger.info(f"✅ Login successful: {credentials.email}")
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        }
    }

@app.post("/api/resume/upload")
def upload_resume(
    file: UploadFile = File(...),
    user_id: int = Form(...)
):
    global resume_id_counter
    
    logger.info(f"📄 Resume upload: User={user_id}, File={file.filename}")
    
    # Check user exists
    user_exists = any(u["id"] == user_id for u in users_db.values())
    if not user_exists:
        raise HTTPException(404, f"User {user_id} not found")
    
    # Validate file type
    if not file.filename.lower().endswith(('.pdf', '.doc', '.docx')):
        raise HTTPException(400, "Only PDF, DOC, DOCX files allowed")
    
    # Save file
    resume_id = resume_id_counter
    resume_id_counter += 1
    
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"resume_{user_id}_{timestamp}_{file.filename}"
    filepath = UPLOAD_DIR / filename
    
    content = file.file.read()
    with open(filepath, "wb") as f:
        f.write(content)
    
    # Store metadata
    resume_data = {
        "id": resume_id,
        "user_id": user_id,
        "filename": filename,
        "original_filename": file.filename,
        "file_size": len(content),
        "uploaded_at": datetime.utcnow().isoformat(),
        "version": 1
    }
    
    resumes_db[resume_id] = resume_data
    
    logger.info(f"✅ Resume saved: ID={resume_id}, File={filename}")
    
    return {
        "resume_id": resume_id,
        "user_id": user_id,
        "filename": file.filename,
        "file_size": len(content),
        "version": 1,
        "uploaded_at": resume_data["uploaded_at"],
        "message": "Resume uploaded successfully!"
    }

@app.get("/api/resume/user/{user_id}")
def get_user_resumes(user_id: int):
    resumes = [r for r in resumes_db.values() if r["user_id"] == user_id]
    return {
        "user_id": user_id,
        "count": len(resumes),
        "resumes": resumes
    }

logger.info("✅ AI Resume Builder API v3.0 initialized!")
