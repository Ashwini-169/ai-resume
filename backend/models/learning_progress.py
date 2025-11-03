"""
Learning Progress model for Dynamic AI Resume Builder
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database.connection import Base

class LearningProgress(Base):
    """
    Learning Progress model - tracks user's skill development journey
    """
    __tablename__ = "learning_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    skill = Column(String(100), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"))
    status = Column(String(50), default="planned")  # planned, in-progress, completed, paused
    progress_percentage = Column(Integer, default=0)
    notes = Column(Text)  # User's personal notes about learning progress
    target_completion_date = Column(DateTime(timezone=True))
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="learning_progress")
    course = relationship("Course")

    def __repr__(self):
        return f"<LearningProgress(user_id={self.user_id}, skill='{self.skill}', status='{self.status}')>"