"""
ATS Scorer API for Dynamic AI Resume Builder
Handles ATS scoring and optimization suggestions
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional

from ..database.connection import get_db
from ..models.resume import MasterResume, TailoredResume
from ..models.job_description import JobDescription
from ..models.user import User
from ..services.ats_scorer_service import ATSScorerService

router = APIRouter()

# Initialize ATS scorer service
ats_service = ATSScorerService()

@router.get("/score", response_model=Dict[str, Any])
async def calculate_ats_score(
    user_id: int = Query(..., description="User ID"),
    resume_id: Optional[int] = Query(None, description="Master resume ID"),
    tailored_resume_id: Optional[int] = Query(None, description="Tailored resume ID"),
    jd_id: int = Query(..., description="Job description ID"),
    db: Session = Depends(get_db)
):
    """
    Calculate ATS score for resume against job description

    Args:
        user_id: User ID
        resume_id: Master resume ID (optional)
        tailored_resume_id: Tailored resume ID (optional)
        jd_id: Job description ID
        db: Database session

    Returns:
        ATS score and detailed analysis
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get job description
        job_description = db.query(JobDescription).filter(
            JobDescription.id == jd_id,
            JobDescription.user_id == user_id
        ).first()

        if not job_description:
            raise HTTPException(status_code=404, detail="Job description not found")

        # Get resume data (master or tailored)
        resume_data = None
        resume_type = None

        if tailored_resume_id:
            tailored_resume = db.query(TailoredResume).filter(
                TailoredResume.id == tailored_resume_id,
                TailoredResume.user_id == user_id
            ).first()
            if not tailored_resume:
                raise HTTPException(status_code=404, detail="Tailored resume not found")
            resume_data = tailored_resume.tailored_data
            resume_type = "tailored"
        elif resume_id:
            master_resume = db.query(MasterResume).filter(
                MasterResume.id == resume_id,
                MasterResume.user_id == user_id
            ).first()
            if not master_resume:
                raise HTTPException(status_code=404, detail="Master resume not found")
            resume_data = master_resume.resume_data
            resume_type = "master"
        else:
            # Use latest master resume
            master_resume = db.query(MasterResume).filter(
                MasterResume.user_id == user_id
            ).order_by(MasterResume.version.desc()).first()
            if not master_resume:
                raise HTTPException(status_code=404, detail="No master resume found")
            resume_data = master_resume.resume_data
            resume_type = "master_latest"

        # Calculate ATS score
        ats_analysis = await ats_service.calculate_ats_score(
            resume_data=resume_data,
            job_description_data={
                "jd_text": job_description.jd_text,
                "extracted_skills": job_description.extracted_skills,
                "title": job_description.title,
                "experience_level": job_description.experience_level
            }
        )

        return {
            "success": True,
            "message": "ATS score calculated successfully",
            "data": {
                "user_id": user_id,
                "resume_type": resume_type,
                "jd_id": jd_id,
                "job_title": job_description.title,
                "ats_analysis": ats_analysis,
                "calculated_at": "2024-01-01T00:00:00Z"
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ATS scoring failed: {str(e)}")

@router.get("/suggestions", response_model=Dict[str, Any])
async def get_ats_optimization_suggestions(
    user_id: int = Query(..., description="User ID"),
    resume_id: Optional[int] = Query(None, description="Master resume ID"),
    jd_id: int = Query(..., description="Job description ID"),
    db: Session = Depends(get_db)
):
    """
    Get ATS optimization suggestions for resume

    Args:
        user_id: User ID
        resume_id: Master resume ID (optional, uses latest if not provided)
        jd_id: Job description ID
        db: Database session

    Returns:
        ATS optimization suggestions
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get job description
        job_description = db.query(JobDescription).filter(
            JobDescription.id == jd_id,
            JobDescription.user_id == user_id
        ).first()

        if not job_description:
            raise HTTPException(status_code=404, detail="Job description not found")

        # Get master resume
        if resume_id:
            master_resume = db.query(MasterResume).filter(
                MasterResume.id == resume_id,
                MasterResume.user_id == user_id
            ).first()
        else:
            master_resume = db.query(MasterResume).filter(
                MasterResume.user_id == user_id
            ).order_by(MasterResume.version.desc()).first()

        if not master_resume:
            raise HTTPException(status_code=404, detail="Master resume not found")

        # Get optimization suggestions
        suggestions = await ats_service.get_optimization_suggestions(
            resume_data=master_resume.resume_data,
            job_description_data={
                "jd_text": job_description.jd_text,
                "extracted_skills": job_description.extracted_skills,
                "title": job_description.title
            }
        )

        return {
            "success": True,
            "data": {
                "resume_id": master_resume.id,
                "resume_version": master_resume.version,
                "jd_id": jd_id,
                "job_title": job_description.title,
                "optimization_suggestions": suggestions
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get optimization suggestions: {str(e)}")

@router.get("/compare", response_model=Dict[str, Any])
async def compare_ats_scores(
    user_id: int = Query(..., description="User ID"),
    master_resume_id: int = Query(..., description="Master resume ID"),
    tailored_resume_id: int = Query(..., description="Tailored resume ID"),
    jd_id: int = Query(..., description="Job description ID"),
    db: Session = Depends(get_db)
):
    """
    Compare ATS scores between master and tailored resumes

    Args:
        user_id: User ID
        master_resume_id: Master resume ID
        tailored_resume_id: Tailored resume ID
        jd_id: Job description ID
        db: Database session

    Returns:
        ATS score comparison
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get job description
        job_description = db.query(JobDescription).filter(
            JobDescription.id == jd_id,
            JobDescription.user_id == user_id
        ).first()

        if not job_description:
            raise HTTPException(status_code=404, detail="Job description not found")

        # Get master resume
        master_resume = db.query(MasterResume).filter(
            MasterResume.id == master_resume_id,
            MasterResume.user_id == user_id
        ).first()

        if not master_resume:
            raise HTTPException(status_code=404, detail="Master resume not found")

        # Get tailored resume
        tailored_resume = db.query(TailoredResume).filter(
            TailoredResume.id == tailored_resume_id,
            TailoredResume.user_id == user_id
        ).first()

        if not tailored_resume:
            raise HTTPException(status_code=404, detail="Tailored resume not found")

        # Calculate ATS scores for both
        master_ats = await ats_service.calculate_ats_score(
            resume_data=master_resume.resume_data,
            job_description_data={
                "jd_text": job_description.jd_text,
                "extracted_skills": job_description.extracted_skills,
                "title": job_description.title
            }
        )

        tailored_ats = await ats_service.calculate_ats_score(
            resume_data=tailored_resume.tailored_data,
            job_description_data={
                "jd_text": job_description.jd_text,
                "extracted_skills": job_description.extracted_skills,
                "title": job_description.title
            }
        )

        # Calculate improvement
        score_improvement = tailored_ats["overall_score"] - master_ats["overall_score"]
        improvement_percentage = (score_improvement / max(master_ats["overall_score"], 1)) * 100

        return {
            "success": True,
            "data": {
                "job_title": job_description.title,
                "master_resume": {
                    "id": master_resume.id,
                    "version": master_resume.version,
                    "ats_score": master_ats
                },
                "tailored_resume": {
                    "id": tailored_resume.id,
                    "ats_score": tailored_ats
                },
                "improvement": {
                    "absolute_change": round(score_improvement, 2),
                    "percentage_change": round(improvement_percentage, 2),
                    "improved": score_improvement > 0
                }
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ATS score comparison failed: {str(e)}")