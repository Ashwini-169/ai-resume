"""
Job Description Analyzer API for Dynamic AI Resume Builder
Handles job description parsing, skill extraction, and analysis
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from pydantic import BaseModel

from ..database.connection import get_db
from ..models.job_description import JobDescription
from ..models.user import User
from ..services.jd_analyzer_service import JDAnalyzerService

router = APIRouter()

# Initialize JD analyzer service
jd_service = JDAnalyzerService()

class JDAnalysisRequest(BaseModel):
    """
    Request model for job description analysis
    """
    user_id: int
    title: str
    company: str = None
    location: str = None
    jd_text: str
    salary_range: str = None
    job_type: str = None

class JDAnalysisResponse(BaseModel):
    """
    Response model for job description analysis
    """
    success: bool
    message: str
    data: Dict[str, Any]

@router.post("/analyze", response_model=JDAnalysisResponse)
async def analyze_job_description(
    request: JDAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze job description and extract skills, requirements, and metadata

    Args:
        request: Job description analysis request
        db: Database session

    Returns:
        Analyzed job description with extracted skills and insights
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == request.user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Analyze job description
        analysis_result = await jd_service.analyze_job_description(
            title=request.title,
            company=request.company,
            location=request.location,
            jd_text=request.jd_text,
            salary_range=request.salary_range,
            job_type=request.job_type
        )

        # Store job description in database
        job_description = JobDescription(
            user_id=request.user_id,
            title=request.title,
            company=request.company,
            location=request.location,
            jd_text=request.jd_text,
            extracted_skills=analysis_result["extracted_skills"],
            experience_level=analysis_result["experience_level"],
            salary_range=request.salary_range,
            job_type=request.job_type
        )

        db.add(job_description)
        db.commit()
        db.refresh(job_description)

        return JDAnalysisResponse(
            success=True,
            message="Job description analyzed successfully",
            data={
                "jd_id": job_description.id,
                "title": job_description.title,
                "company": job_description.company,
                "extracted_skills": analysis_result["extracted_skills"],
                "experience_level": analysis_result["experience_level"],
                "skill_categories": analysis_result["skill_categories"],
                "requirements_analysis": analysis_result["requirements_analysis"],
                "created_at": job_description.created_at
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Job description analysis failed: {str(e)}")

@router.get("/{jd_id}", response_model=Dict[str, Any])
async def get_job_description(jd_id: int, db: Session = Depends(get_db)):
    """
    Get analyzed job description by ID

    Args:
        jd_id: Job description ID
        db: Database session

    Returns:
        Job description data with analysis results
    """
    try:
        job_description = db.query(JobDescription).filter(
            JobDescription.id == jd_id
        ).first()

        if not job_description:
            raise HTTPException(status_code=404, detail="Job description not found")

        return {
            "success": True,
            "data": {
                "jd_id": job_description.id,
                "user_id": job_description.user_id,
                "title": job_description.title,
                "company": job_description.company,
                "location": job_description.location,
                "jd_text": job_description.jd_text,
                "extracted_skills": job_description.extracted_skills,
                "experience_level": job_description.experience_level,
                "salary_range": job_description.salary_range,
                "job_type": job_description.job_type,
                "created_at": job_description.created_at
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve job description: {str(e)}")

@router.get("/user/{user_id}", response_model=Dict[str, Any])
async def get_user_job_descriptions(user_id: int, db: Session = Depends(get_db)):
    """
    Get all job descriptions for a user

    Args:
        user_id: User ID
        db: Database session

    Returns:
        List of user's job descriptions
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get all job descriptions for user
        job_descriptions = db.query(JobDescription).filter(
            JobDescription.user_id == user_id
        ).order_by(JobDescription.created_at.desc()).all()

        if not job_descriptions:
            return {
                "success": True,
                "data": [],
                "message": "No job descriptions found"
            }

        jd_list = []
        for jd in job_descriptions:
            jd_list.append({
                "jd_id": jd.id,
                "title": jd.title,
                "company": jd.company,
                "location": jd.location,
                "experience_level": jd.experience_level,
                "job_type": jd.job_type,
                "created_at": jd.created_at
            })

        return {
            "success": True,
            "data": jd_list
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve job descriptions: {str(e)}")

@router.delete("/{jd_id}", response_model=Dict[str, Any])
async def delete_job_description(jd_id: int, db: Session = Depends(get_db)):
    """
    Delete a job description

    Args:
        jd_id: Job description ID
        db: Database session

    Returns:
        Deletion confirmation
    """
    try:
        job_description = db.query(JobDescription).filter(
            JobDescription.id == jd_id
        ).first()

        if not job_description:
            raise HTTPException(status_code=404, detail="Job description not found")

        db.delete(job_description)
        db.commit()

        return {
            "success": True,
            "message": "Job description deleted successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete job description: {str(e)}")