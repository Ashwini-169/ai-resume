"""
Course model for Dynamic AI Resume Builder
"""

from sqlalchemy import Column, Integer, String, DateTime, DECIMAL, Text
from sqlalchemy.sql import func
from ..database.connection import Base

class Course(Base):
    """
    Course model - curated learning resources for skill development
    """
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    skill = Column(String(100), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    platform = Column(String(100), nullable=False)
    url = Column(String(500), nullable=False)
    rating = Column(DECIMAL(3, 2))
    duration = Column(String(100))  # e.g., "4 weeks", "2 hours", "Self-paced"
    level = Column(String(50))  # beginner, intermediate, advanced
    price = Column(DECIMAL(10, 2))
    description = Column(Text)
    instructor = Column(String(255))
    language = Column(String(50), default="English")
    last_verified = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<Course(id={self.id}, skill='{self.skill}', platform='{self.platform}', title='{self.title}')>"