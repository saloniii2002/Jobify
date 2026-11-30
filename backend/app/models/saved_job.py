from sqlalchemy import Column, Integer, String, Text, Enum, DateTime, ForeignKey, func, UniqueConstraint
from app.core.database import Base

class SavedJob(Base):
    __tablename__ = "saved_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    status = Column(
        Enum("saved", "applied", "assessment", "interview", "offered", "rejected", "withdrawn"),
        nullable=False, default="saved"
    )
    notes = Column(Text, nullable=True)
    saved_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint('user_id', 'job_id', name='uq_saved_user_job'),
    )
