"""
Resume Parser API for Dynamic AI Resume Builder
Handles resume upload, parsing, and storage functionality
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
import json
import os
import uuid
from pathlib import Path

from ..database.connection import get_db
from ..models.resume import MasterResume
from ..models.user import User
from ..services.resume_parser_service import ResumeParserService

router = APIRouter()

# Initialize resume parser service
parser_service = ResumeParserService()

@router.post("/upload", response_model=Dict[str, Any])
async def upload_resume(
    file: UploadFile = File(...),
    user_id: int = Form(...),
    resume_data: Optional[str] = Form(None),  # For manual entry
    db: Session = Depends(get_db)
):
    """
    Upload and parse a resume file (PDF/DOCX) or accept manual resume data

    Args:
        file: Resume file (PDF/DOCX) - optional if resume_data provided
        user_id: User ID
        resume_data: JSON string of manually entered resume data - optional if file provided
        db: Database session

    Returns:
        Parsed resume data and storage confirmation
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Check if file or manual data is provided
        if not file and not resume_data:
            raise HTTPException(
                status_code=400,
                detail="Either file or resume_data must be provided"
            )

        # Process resume
        if file:
            # Parse uploaded file
            if file.content_type not in ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:
                raise HTTPException(
                    status_code=400,
                    detail="Only PDF and DOCX files are supported"
                )

            # Save uploaded file
            uploads_dir = Path("uploads/resumes")
            uploads_dir.mkdir(parents=True, exist_ok=True)

            file_extension = ".pdf" if file.content_type == "application/pdf" else ".docx"
            filename = f"{uuid.uuid4()}{file_extension}"
            file_path = uploads_dir / filename

            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)

            # Parse resume file
            parsed_data = await parser_service.parse_resume_file(str(file_path))

        else:
            # Parse manual resume data
            try:
                parsed_data = json.loads(resume_data)
            except json.JSONDecodeError:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid JSON format for resume_data"
                )

            # Validate resume structure
            parsed_data = await parser_service.validate_resume_structure(parsed_data)

        # Get latest version for this user
        latest_resume = db.query(MasterResume).filter(
            MasterResume.user_id == user_id
        ).order_by(MasterResume.version.desc()).first()

        version = (latest_resume.version + 1) if latest_resume else 1

        # Store master resume
        master_resume = MasterResume(
            user_id=user_id,
            resume_data=parsed_data,
            pdf_path=str(file_path) if file else None,
            version=version
        )

        db.add(master_resume)
        db.commit()
        db.refresh(master_resume)

        return {
            "success": True,
            "message": "Resume uploaded and parsed successfully",
            "data": {
                "resume_id": master_resume.id,
                "version": version,
                "parsed_data": parsed_data,
                "file_path": str(file_path) if file else None
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Resume parsing failed: {str(e)}")

@router.get("/master/{user_id}", response_model=Dict[str, Any])
async def get_master_resume(user_id: int, db: Session = Depends(get_db)):
    """
    Get the latest master resume for a user

    Args:
        user_id: User ID
        db: Database session

    Returns:
        Master resume data
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get latest master resume
        master_resume = db.query(MasterResume).filter(
            MasterResume.user_id == user_id
        ).order_by(MasterResume.version.desc()).first()

        if not master_resume:
            raise HTTPException(status_code=404, detail="No master resume found")

        return {
            "success": True,
            "data": {
                "resume_id": master_resume.id,
                "version": master_resume.version,
                "resume_data": master_resume.resume_data,
                "pdf_path": master_resume.pdf_path,
                "created_at": master_resume.created_at,
                "updated_at": master_resume.updated_at
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve master resume: {str(e)}")

@router.get("/history/{user_id}", response_model=Dict[str, Any])
async def get_resume_history(user_id: int, db: Session = Depends(get_db)):
    """
    Get version history of master resumes for a user

    Args:
        user_id: User ID
        db: Database session

    Returns:
        List of resume versions
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get all master resumes for user
        resumes = db.query(MasterResume).filter(
            MasterResume.user_id == user_id
        ).order_by(MasterResume.version.desc()).all()

        if not resumes:
            return {
                "success": True,
                "data": [],
                "message": "No resume history found"
            }

        history = []
        for resume in resumes:
            history.append({
                "resume_id": resume.id,
                "version": resume.version,
                "created_at": resume.created_at,
                "updated_at": resume.updated_at,
                "has_pdf": bool(resume.pdf_path)
            })

        return {
            "success": True,
            "data": history
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve resume history: {str(e)}")

@router.put("/master/{user_id}", response_model=Dict[str, Any])
async def update_master_resume(
    user_id: int,
    resume_data: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """
    Update master resume with new data (creates new version)

    Args:
        user_id: User ID
        resume_data: Updated resume data
        db: Database session

    Returns:
        Updated resume data with new version
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get latest version
        latest_resume = db.query(MasterResume).filter(
            MasterResume.user_id == user_id
        ).order_by(MasterResume.version.desc()).first()

        version = (latest_resume.version + 1) if latest_resume else 1

        # Validate resume structure
        validated_data = await parser_service.validate_resume_structure(resume_data)

        # Create new master resume version
        master_resume = MasterResume(
            user_id=user_id,
            resume_data=validated_data,
            version=version
        )

        db.add(master_resume)
        db.commit()
        db.refresh(master_resume)

        return {
            "success": True,
            "message": "Master resume updated successfully",
            "data": {
                "resume_id": master_resume.id,
                "version": version,
                "resume_data": validated_data,
                "created_at": master_resume.created_at
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update master resume: {str(e)}")