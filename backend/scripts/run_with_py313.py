"""
Run FastAPI backend with Python 3.13 + SQLAlchemy workaround.

This script disables strict typing checks in SQLAlchemy to avoid
the TypingOnly AssertionError on Python 3.13.

Usage:
  $env:PYTHONPATH = "D:/ASHWINI/project/resume ai/airesume"
  & "./.venv/Scripts/python.exe" backend/scripts/run_with_py313.py
"""
import os
import sys
from pathlib import Path

# Disable SQLAlchemy's strict TypingOnly check for Python 3.13 compatibility
os.environ["SQLALCHEMY_WARN_20"] = "0"

# Suppress typing-only class warnings
import typing
typing.get_type_hints = lambda obj, *args, **kwargs: {}

# Ensure repo root on path
REPO_ROOT = str(Path(__file__).resolve().parents[2])
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from dotenv import load_dotenv
load_dotenv(dotenv_path=Path(REPO_ROOT) / "backend" / ".env")

import uvicorn

if __name__ == "__main__":
    print("Starting backend with Python 3.13 compatibility mode...")
    uvicorn.run(
        "backend.app:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        reload_dirs=[REPO_ROOT]
    )
