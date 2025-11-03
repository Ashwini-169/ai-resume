"""
Job Description model for Dynamic AI Resume Builder
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database.connection import Base

class JobDescription(Base):
    """
    Job Description model - analyzed job postings with extracted skills
    """
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    company = Column(String(255))
    location = Column(String(255))
    jd_text = Column(Text, nullable=False)
    extracted_skills = Column(JSON)  # Structured skill data from NLP analysis
    experience_level = Column(String(50))  # junior, mid, senior, etc.
    salary_range = Column(String(100))
    job_type = Column(String(50))  # full-time, contract, remote, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="job_descriptions")
    tailored_resumes = relationship("TailoredResume", back_populates="job_description")

    def __repr__(self):
        return f"<JobDescription(id={self.id}, title='{self.title}', experience_level='{self.experience_level}')>"