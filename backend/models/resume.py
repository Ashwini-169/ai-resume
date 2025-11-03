"""
Resume models for Dynamic AI Resume Builder
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, DECIMAL, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database.connection import Base

class MasterResume(Base):
    """
    Master Resume model - user's primary resume that never gets modified
    """
    __tablename__ = "master_resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_data = Column(JSON, nullable=False)  # Structured resume data
    pdf_path = Column(String(500))
    version = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="master_resumes")
    tailored_resumes = relationship("TailoredResume", back_populates="master_resume")

    def __repr__(self):
        return f"<MasterResume(id={self.id}, user_id={self.user_id}, version={self.version})>"

class TailoredResume(Base):
    """
    Tailored Resume model - AI-generated resumes for specific job descriptions
    """
    __tablename__ = "tailored_resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    master_resume_id = Column(Integer, ForeignKey("master_resumes.id"), nullable=False)
    jd_id = Column(Integer, ForeignKey("job_descriptions.id"), nullable=False)
    tailored_data = Column(JSON, nullable=False)  # AI-modified resume data
    pdf_path = Column(String(500))
    ats_score = Column(DECIMAL(5, 2))
    improvement_summary = Column(Text)  # AI-generated summary of improvements
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="tailored_resumes")
    master_resume = relationship("MasterResume", back_populates="tailored_resumes")
    job_description = relationship("JobDescription", back_populates="tailored_resumes")

    def __repr__(self):
        return f"<TailoredResume(id={self.id}, user_id={self.user_id}, ats_score={self.ats_score})>"