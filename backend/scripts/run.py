#!/usr/bin/env python
"""
Run FastAPI backend with Python 3.13 without uvicorn reload.
This avoids the multiprocessing subprocess typing issues.
"""
import sys
from pathlib import Path

# Ensure repo root on path FIRST
REPO_ROOT = str(Path(__file__).resolve().parents[2])
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

# Set environment
import os
os.environ["PYTHONPATH"] = REPO_ROOT
os.environ.setdefault("SQLALCHEMY_WARN_20", "0")

from dotenv import load_dotenv
load_dotenv(dotenv_path=Path(REPO_ROOT) / "backend" / ".env")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting backend on http://127.0.0.1:8000")
    print("📚 API docs: http://127.0.0.1:8000/docs")
    print("   (reload mode disabled for Python 3.13 compatibility)\n")
    
    uvicorn.run(
        "backend.app:app",
        host="127.0.0.1",
        port=8000,
        reload=False,  # Disable reload to avoid subprocess issues
        log_level="info"
    )
