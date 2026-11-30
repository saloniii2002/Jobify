from sqlalchemy import Column, Integer, Text, Enum, DateTime, ForeignKey, func
from app.core.database import Base

class JobSyncLog(Base):
    __tablename__ = "job_sync_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_id = Column(Integer, ForeignKey("job_sources.id", ondelete="CASCADE"), nullable=False, index=True)
    started_at = Column(DateTime, nullable=False, server_default=func.now())
    completed_at = Column(DateTime, nullable=True)
    jobs_fetched = Column(Integer, default=0)
    jobs_added = Column(Integer, default=0)
    duplicates_skipped = Column(Integer, default=0)
    status = Column(Enum("running", "success", "partial", "failed"), nullable=False, default="running")
    error_message = Column(Text, nullable=True)
