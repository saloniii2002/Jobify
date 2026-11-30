from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, DECIMAL, func, UniqueConstraint
from app.core.database import Base

class JobMatch(Base):
    __tablename__ = "job_matches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    match_score = Column(DECIMAL(5, 4), nullable=False)
    matched_skills = Column(JSON, nullable=True)
    missing_skills = Column(JSON, nullable=True)
    explanation = Column(Text, nullable=True)
    embedding_model = Column(String(100), nullable=True)
    calculated_at = Column(DateTime, nullable=False, server_default=func.now())

    __table_args__ = (
        UniqueConstraint('user_id', 'resume_id', 'job_id', name='uq_match_user_resume_job'),
    )
