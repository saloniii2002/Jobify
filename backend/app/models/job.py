from sqlalchemy import Column, Integer, String, Text, Enum, Date, DateTime, ForeignKey, JSON, Boolean, UniqueConstraint, func
from app.core.database import Base


class JobSource(Base):
    __tablename__ = "job_sources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    api_base_url = Column(String(255), nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    requires_key = Column(Boolean, nullable=False, default=True)
    last_synced_at = Column(DateTime, nullable=True)


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_id = Column(Integer, ForeignKey("job_sources.id", ondelete="RESTRICT"), nullable=False, index=True)
    external_id = Column(String(255), nullable=False)
    title = Column(String(255), nullable=False)
    company = Column(String(255), nullable=True)
    location = Column(String(255), nullable=True)
    description = Column(Text(length=4294967295), nullable=True)
    required_skills = Column(JSON, nullable=True)
    experience_required = Column(String(100), nullable=True)
    job_type = Column(
        Enum("full-time", "part-time", "contract", "internship", "remote", "any"),
        default="full-time",
    )
    salary_range = Column(String(100), nullable=True)
    posted_date = Column(Date, nullable=True)
    application_url = Column(String(1000), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    fetched_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint("source_id", "external_id", name="uq_job_source_external"),
    )
