from sqlalchemy import Column, Integer, String, Text, Enum, DateTime, ForeignKey, JSON, Boolean, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    file_name = Column(String(255), nullable=False)
    storage_path = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer, nullable=True)
    parse_status = Column(Enum("pending", "success", "failed"), nullable=False, default="pending")
    raw_text = Column(Text(length=4294967295), nullable=True)  # LONGTEXT
    uploaded_at = Column(DateTime, nullable=False, server_default=func.now())
    parsed_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)

    extracted_data = relationship(
        "ResumeExtractedData",
        back_populates="resume",
        uselist=False,
        cascade="all, delete-orphan",
    )

class ResumeExtractedData(Base):
    __tablename__ = "resume_extracted_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), unique=True, nullable=False)
    technical_skills = Column(JSON, nullable=True)
    soft_skills = Column(JSON, nullable=True)
    education = Column(JSON, nullable=True)
    experience = Column(JSON, nullable=True)
    certifications = Column(JSON, nullable=True)
    projects = Column(JSON, nullable=True)
    improvement_suggestions = Column(JSON, nullable=True)
    extraction_model = Column(String(100), nullable=True)
    extracted_at = Column(DateTime, nullable=False, server_default=func.now())

    resume = relationship("Resume", back_populates="extracted_data")
