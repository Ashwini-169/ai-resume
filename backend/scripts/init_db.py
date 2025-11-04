"""
Initialize database tables using SQLAlchemy metadata.

Usage:
  - Ensure backend/.env has a valid DATABASE_URL pointing to your cloud Postgres
  - Run with the venv Python from repo root so `backend` can be imported, e.g.:
      $env:PYTHONPATH = "D:/ASHWINI/project/resume ai/airesume"  # PowerShell
      ./.venv/Scripts/python.exe backend/scripts/init_db.py
"""
import os
import sys
from pathlib import Path

# Ensure repo root is on PYTHONPATH when running directly
REPO_ROOT = str(Path(__file__).resolve().parents[2])
if REPO_ROOT not in sys.path:
    sys.path.append(REPO_ROOT)

from dotenv import load_dotenv  # type: ignore

load_dotenv(dotenv_path=Path(REPO_ROOT) / "backend" / ".env")

from backend.database.connection import init_db  # noqa: E402

if __name__ == "__main__":
    init_db()
    print("Database tables created (if not already present).")
