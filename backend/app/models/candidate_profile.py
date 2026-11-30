from sqlalchemy import Column, Integer, String, Text, Enum, DateTime, ForeignKey, func
from app.core.database import Base

class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    target_role = Column(String(150), nullable=True)
    experience_level = Column(Enum("fresher", "entry", "junior", "mid", "senior", "lead"), default="fresher")
    preferred_location = Column(String(150), nullable=True)
    preferred_job_type = Column(Enum("remote", "onsite", "hybrid", "full-time", "part-time", "contract", "internship", "any"), default="any")
    skills_summary = Column(Text, nullable=True)
    bio = Column(Text, nullable=True)
    linkedin_url = Column(String(255), nullable=True)
    github_url = Column(String(255), nullable=True)
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
