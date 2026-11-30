from sqlalchemy import Column, Integer, String, Enum, DateTime, ForeignKey, JSON, SmallInteger, func
from app.core.database import Base

class SkillGapAnalysis(Base):
    __tablename__ = "skill_gap_analyses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    target_role = Column(String(150), nullable=False)
    missing_skills = Column(JSON, nullable=True)
    priority_skills = Column(JSON, nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

class LearningRoadmap(Base):
    __tablename__ = "learning_roadmaps"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    gap_analysis_id = Column(Integer, ForeignKey("skill_gap_analyses.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

class RoadmapItem(Base):
    __tablename__ = "roadmap_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    roadmap_id = Column(Integer, ForeignKey("learning_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_name = Column(String(150), nullable=False)
    description = Column(String(1000), nullable=True)
    resources = Column(JSON, nullable=True)
    priority = Column(Enum("high", "medium", "low"), nullable=False, default="medium")
    order_index = Column(SmallInteger, nullable=False, default=0)
    status = Column(Enum("not_started", "in_progress", "completed"), nullable=False, default="not_started")
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
