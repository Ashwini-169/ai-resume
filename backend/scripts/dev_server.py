"""
Minimal FastAPI dev server that avoids early SQLAlchemy import on Python 3.13.

This server provides basic health check and docs endpoints, and delays
database initialization until a route that needs it is accessed.

Usage:
  $env:PYTHONPATH = "D:/ASHWINI/project/resume ai/airesume"
  & "./.venv/Scripts/python.exe" backend/scripts/dev_server.py
"""
import os
import sys
from pathlib import Path

# Ensure repo root is on PYTHONPATH
REPO_ROOT = str(Path(__file__).resolve().parents[2])
if REPO_ROOT not in sys.path:
    sys.path.append(REPO_ROOT)

from dotenv import load_dotenv
load_dotenv(dotenv_path=Path(REPO_ROOT) / "backend" / ".env")

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Dynamic AI Resume Builder API (Dev Server)",
    description="Minimal dev server with deferred DB init",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global DB module (loaded on first request)
_db_module = None

def get_db_module():
    """Lazily load database modules to avoid Python 3.13 + SQLAlchemy init issues."""
    global _db_module
    if _db_module is None:
        try:
            from backend.database.connection import get_db, init_db
            from backend.api import resume_parser, jd_analyzer, gap_analyzer, resume_tailor, ats_scorer
            _db_module = {
                "get_db": get_db,
                "init_db": init_db,
                "resume_parser": resume_parser,
                "jd_analyzer": jd_analyzer,
                "gap_analyzer": gap_analyzer,
                "resume_tailor": resume_tailor,
                "ats_scorer": ats_scorer,
            }
        except Exception as e:
            print(f"Error loading DB modules: {e}")
            _db_module = None
    return _db_module

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Dynamic AI Resume Builder API (Dev)",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    db_mod = get_db_module()
    db_status = "ready" if db_mod else "not initialized"
    return {
        "status": "healthy",
        "service": "backend-api-dev",
        "database": db_status
    }

@app.on_event("startup")
async def startup_event():
    """Initialize database on server startup."""
    db_mod = get_db_module()
    if db_mod and db_mod.get("init_db"):
        try:
            db_mod["init_db"]()
            print("✓ Database tables initialized")
        except Exception as e:
            print(f"✗ Database init error: {e}")

if __name__ == "__main__":
    print("Starting Dev Server on http://127.0.0.1:8000")
    uvicorn.run(
        "backend.scripts.dev_server:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        reload_dirs=[REPO_ROOT]
    )
