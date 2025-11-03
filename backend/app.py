"""
Dynamic AI Resume Builder - Backend API Service
FastAPI application for resume processing, job description analysis, and AI-powered resume tailoring
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import uvicorn
import os
from dotenv import load_dotenv

from .database.connection import get_db
from .api import resume_parser, jd_analyzer, gap_analyzer, resume_tailor, ats_scorer

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Dynamic AI Resume Builder API",
    description="AI-powered resume tailoring and skill gap analysis service",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Include API routers
app.include_router(resume_parser.router, prefix="/api/resume", tags=["resume"])
app.include_router(jd_analyzer.router, prefix="/api/jd", tags=["job-description"])
app.include_router(gap_analyzer.router, prefix="/api/gap", tags=["skill-gap"])
app.include_router(resume_tailor.router, prefix="/api/tailor", tags=["resume-tailoring"])
app.include_router(ats_scorer.router, prefix="/api/ats", tags=["ats-scoring"])

# Serve uploaded files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Dynamic AI Resume Builder API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "backend-api"}

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True if os.getenv("ENVIRONMENT") == "development" else False
    )