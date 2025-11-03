"""
Resume Tailor API for Dynamic AI Resume Builder
Handles AI-powered resume tailoring for specific job descriptions
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any
from pydantic import BaseModel

from ..database.connection import get_db
from ..models.resume import MasterResume, TailoredResume
from ..models.job_description import JobDescription
from ..models.user import User

router = APIRouter()

class ResumeTailorRequest(BaseModel):
    """
    Request model for resume tailoring
    """
    user_id: int
    master_resume_id: int
    jd_id: int

@router.post("/generate", response_model=Dict[str, Any])
async def generate_tailored_resume(
    request: ResumeTailorRequest,
    db: Session = Depends(get_db)
):
    """
    Generate AI-tailored resume for specific job description

    Args:
        request: Resume tailoring request
        db: Database session

    Returns:
        Generated tailored resume
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == request.user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get master resume
        master_resume = db.query(MasterResume).filter(
            MasterResume.id == request.master_resume_id,
            MasterResume.user_id == request.user_id
        ).first()

        if not master_resume:
            raise HTTPException(status_code=404, detail="Master resume not found")

        # Get job description
        job_description = db.query(JobDescription).filter(
            JobDescription.id == request.jd_id,
            JobDescription.user_id == request.user_id
        ).first()

        if not job_description:
            raise HTTPException(status_code=404, detail="Job description not found")

        # For now, return the master resume as-is (placeholder)
        # In production, this would integrate with LLM services
        tailored_data = master_resume.resume_data.copy()
        tailored_data["tailoring_metadata"] = {
            "job_title": job_description.title,
            "company": job_description.company,
            "tailored_at": "2024-01-01T00:00:00Z",
            "improvements_made": []
        }

        # Create tailored resume record
        tailored_resume = TailoredResume(
            user_id=request.user_id,
            master_resume_id=request.master_resume_id,
            jd_id=request.jd_id,
            tailored_data=tailored_data,
            ats_score=75.0,  # Placeholder score
            improvement_summary="Resume tailored to match job requirements"
        )

        db.add(tailored_resume)
        db.commit()
        db.refresh(tailored_resume)

        return {
            "success": True,
            "message": "Tailored resume generated successfully",
            "data": {
                "tailored_resume_id": tailored_resume.id,
                "master_resume_id": master_resume.id,
                "jd_id": job_description.id,
                "job_title": job_description.title,
                "tailored_data": tailored_data,
                "ats_score": float(tailored_resume.ats_score),
                "created_at": tailored_resume.created_at
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Resume tailoring failed: {str(e)}")

@router.get("/tailored/{tailored_id}", response_model=Dict[str, Any])
async def get_tailored_resume(tailored_id: int, db: Session = Depends(get_db)):
    """
    Get tailored resume by ID

    Args:
        tailored_id: Tailored resume ID
        db: Database session

    Returns:
        Tailored resume data
    """
    try:
        tailored_resume = db.query(TailoredResume).filter(
            TailoredResume.id == tailored_id
        ).first()

        if not tailored_resume:
            raise HTTPException(status_code=404, detail="Tailored resume not found")

        return {
            "success": True,
            "data": {
                "tailored_resume_id": tailored_resume.id,
                "user_id": tailored_resume.user_id,
                "master_resume_id": tailored_resume.master_resume_id,
                "jd_id": tailored_resume.jd_id,
                "tailored_data": tailored_resume.tailored_data,
                "ats_score": float(tailored_resume.ats_score),
                "improvement_summary": tailored_resume.improvement_summary,
                "created_at": tailored_resume.created_at
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve tailored resume: {str(e)}")

@router.get("/user/{user_id}", response_model=Dict[str, Any])
async def get_user_tailored_resumes(user_id: int, db: Session = Depends(get_db)):
    """
    Get all tailored resumes for a user

    Args:
        user_id: User ID
        db: Database session

    Returns:
        List of user's tailored resumes
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get all tailored resumes for user
        tailored_resumes = db.query(TailoredResume).filter(
            TailoredResume.user_id == user_id
        ).order_by(TailoredResume.created_at.desc()).all()

        if not tailored_resumes:
            return {
                "success": True,
                "data": [],
                "message": "No tailored resumes found"
            }

        resume_list = []
        for resume in tailored_resumes:
            resume_list.append({
                "tailored_resume_id": resume.id,
                "master_resume_id": resume.master_resume_id,
                "jd_id": resume.jd_id,
                "ats_score": float(resume.ats_score),
                "created_at": resume.created_at
            })

        return {
            "success": True,
            "data": resume_list
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve tailored resumes: {str(e)}")