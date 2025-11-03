"""
Skill Gap Analyzer API for Dynamic AI Resume Builder
Handles comparison between resume skills and job description requirements
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional

from ..database.connection import get_db
from ..models.resume import MasterResume
from ..models.job_description import JobDescription
from ..models.user import User
from ..services.gap_analyzer_service import GapAnalyzerService

router = APIRouter()

# Initialize gap analyzer service
gap_service = GapAnalyzerService()

@router.get("/analysis", response_model=Dict[str, Any])
async def analyze_skill_gap(
    user_id: int = Query(..., description="User ID"),
    resume_id: Optional[int] = Query(None, description="Master resume ID (optional, uses latest if not provided)"),
    jd_id: int = Query(..., description="Job description ID"),
    db: Session = Depends(get_db)
):
    """
    Analyze skill gap between resume and job description

    Args:
        user_id: User ID
        resume_id: Master resume ID (optional, uses latest if not provided)
        jd_id: Job description ID
        db: Database session

    Returns:
        Comprehensive skill gap analysis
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

        # Get master resume (use latest if not specified)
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

        # Perform skill gap analysis
        gap_analysis = await gap_service.analyze_skill_gap(
            resume_data=master_resume.resume_data,
            job_description_data={
                "extracted_skills": job_description.extracted_skills,
                "experience_level": job_description.experience_level,
                "title": job_description.title,
                "jd_text": job_description.jd_text
            }
        )

        return {
            "success": True,
            "message": "Skill gap analysis completed successfully",
            "data": {
                "analysis_id": f"gap_{user_id}_{jd_id}_{master_resume.id}",
                "user_id": user_id,
                "resume_id": master_resume.id,
                "resume_version": master_resume.version,
                "jd_id": jd_id,
                "job_title": job_description.title,
                "gap_analysis": gap_analysis,
                "created_at": master_resume.updated_at
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Skill gap analysis failed: {str(e)}")

@router.get("/summary/{user_id}", response_model=Dict[str, Any])
async def get_gap_analysis_summary(
    user_id: int,
    limit: int = Query(10, description="Number of recent analyses to return"),
    db: Session = Depends(get_db)
):
    """
    Get summary of recent skill gap analyses for a user

    Args:
        user_id: User ID
        limit: Number of recent analyses to return
        db: Database session

    Returns:
        Summary of recent skill gap analyses
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get recent job descriptions
        recent_jds = db.query(JobDescription).filter(
            JobDescription.user_id == user_id
        ).order_by(JobDescription.created_at.desc()).limit(limit).all()

        if not recent_jds:
            return {
                "success": True,
                "data": [],
                "message": "No job descriptions found for gap analysis"
            }

        # Get latest master resume
        master_resume = db.query(MasterResume).filter(
            MasterResume.user_id == user_id
        ).order_by(MasterResume.version.desc()).first()

        if not master_resume:
            raise HTTPException(status_code=404, detail="Master resume not found")

        summaries = []
        for jd in recent_jds:
            # Perform quick gap analysis
            gap_summary = await gap_service.get_gap_summary(
                resume_data=master_resume.resume_data,
                jd_skills=jd.extracted_skills
            )

            summaries.append({
                "jd_id": jd.id,
                "job_title": jd.title,
                "company": jd.company,
                "gap_summary": gap_summary,
                "created_at": jd.created_at
            })

        return {
            "success": True,
            "data": {
                "resume_version": master_resume.version,
                "gap_analyses": summaries
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get gap analysis summary: {str(e)}")

@router.get("/recommendations/{user_id}", response_model=Dict[str, Any])
async def get_skill_improvement_recommendations(
    user_id: int,
    jd_id: int = Query(..., description="Job description ID for targeted recommendations"),
    priority_only: bool = Query(False, description="Return only high-priority gaps"),
    db: Session = Depends(get_db)
):
    """
    Get skill improvement recommendations based on gap analysis

    Args:
        user_id: User ID
        jd_id: Job description ID
        priority_only: Return only high-priority gaps
        db: Database session

    Returns:
        Skill improvement recommendations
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

        # Get latest master resume
        master_resume = db.query(MasterResume).filter(
            MasterResume.user_id == user_id
        ).order_by(MasterResume.version.desc()).first()

        if not master_resume:
            raise HTTPException(status_code=404, detail="Master resume not found")

        # Get improvement recommendations
        recommendations = await gap_service.get_improvement_recommendations(
            resume_data=master_resume.resume_data,
            job_description_data={
                "extracted_skills": job_description.extracted_skills,
                "experience_level": job_description.experience_level,
                "title": job_description.title
            },
            priority_only=priority_only
        )

        return {
            "success": True,
            "data": {
                "jd_id": jd_id,
                "job_title": job_description.title,
                "resume_version": master_resume.version,
                "recommendations": recommendations
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get improvement recommendations: {str(e)}")

@router.post("/compare-multiple", response_model=Dict[str, Any])
async def compare_multiple_jds(
    user_id: int,
    jd_ids: List[int],
    db: Session = Depends(get_db)
):
    """
    Compare resume against multiple job descriptions

    Args:
        user_id: User ID
        jd_ids: List of job description IDs
        db: Database session

    Returns:
        Comparative analysis across multiple job descriptions
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if len(jd_ids) > 10:
            raise HTTPException(status_code=400, detail="Maximum 10 job descriptions can be compared at once")

        # Get job descriptions
        job_descriptions = db.query(JobDescription).filter(
            JobDescription.id.in_(jd_ids),
            JobDescription.user_id == user_id
        ).all()

        if len(job_descriptions) != len(jd_ids):
            raise HTTPException(status_code=404, detail="One or more job descriptions not found")

        # Get latest master resume
        master_resume = db.query(MasterResume).filter(
            MasterResume.user_id == user_id
        ).order_by(MasterResume.version.desc()).first()

        if not master_resume:
            raise HTTPException(status_code=404, detail="Master resume not found")

        # Perform comparative analysis
        comparative_analysis = await gap_service.compare_multiple_jds(
            resume_data=master_resume.resume_data,
            job_descriptions=[
                {
                    "id": jd.id,
                    "title": jd.title,
                    "extracted_skills": jd.extracted_skills,
                    "experience_level": jd.experience_level
                }
                for jd in job_descriptions
            ]
        )

        return {
            "success": True,
            "data": {
                "resume_version": master_resume.version,
                "comparison_count": len(job_descriptions),
                "comparative_analysis": comparative_analysis
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Multiple JD comparison failed: {str(e)}")