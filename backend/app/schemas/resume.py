from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List, Dict, Any, Union
from datetime import datetime

class ContactInfo(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None

class EducationItem(BaseModel):
    institution: str
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    grade_or_gpa: Optional[str] = None

class ExperienceItem(BaseModel):
    company: str
    title: str
    location: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_current: bool = False
    description: Optional[str] = None
    highlights: List[str] = Field(default_factory=list)

class ProjectItem(BaseModel):
    name: str
    description: Optional[str] = None
    technologies: List[str] = Field(default_factory=list)
    link: Optional[str] = None

class StructuredResumeAnalysis(BaseModel):
    candidate_summary: Optional[str] = None
    contact_info: Optional[ContactInfo] = None
    technical_skills: List[str] = Field(default_factory=list)
    skills_by_category: Optional[Dict[str, List[str]]] = None
    soft_skills: List[str] = Field(default_factory=list)
    education: List[EducationItem] = Field(default_factory=list)
    experience: List[ExperienceItem] = Field(default_factory=list)
    internships: List[ExperienceItem] = Field(default_factory=list)
    projects: List[ProjectItem] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    improvement_suggestions: List[str] = Field(default_factory=list)
    extraction_model: str = "heuristic-nlp"

class ResumeExtractedDataResponse(BaseModel):
    id: int
    resume_id: int
    candidate_summary: Optional[str] = None
    technical_skills: Optional[List[str]] = None
    skills_by_category: Optional[Dict[str, List[str]]] = None
    soft_skills: Optional[List[str]] = None
    education: Optional[Any] = None
    experience: Optional[Any] = None
    certifications: Optional[Any] = None
    projects: Optional[Any] = None
    improvement_suggestions: Optional[List[str]] = None
    extraction_model: Optional[str] = None
    extracted_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class ResumeResponse(BaseModel):
    id: int
    user_id: str
    file_name: str
    file_size_bytes: Optional[int] = None
    parse_status: str
    is_active: bool = True
    uploaded_at: datetime
    parsed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    extracted_data: Optional[ResumeExtractedDataResponse] = None

    model_config = ConfigDict(from_attributes=True)

class ResumeUploadResponse(BaseModel):
    resume_id: int
    file_name: str
    parse_status: str
    message: str
    is_scanned: bool = False
    extracted_data: Optional[ResumeExtractedDataResponse] = None

class ResumeListResponse(BaseModel):
    items: List[ResumeResponse]
    total: int
